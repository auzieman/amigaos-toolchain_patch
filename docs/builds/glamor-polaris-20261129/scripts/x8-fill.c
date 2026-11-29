/* glamor fills read back zero with auzieman's Mesa 25.0.7 on the A1222, while PutImage is correct.
 * Isolate the draw feature at fault: offscreen desktop GL (as glamor) on GBM (render node), 64x64 RGBA8 FBO, one feature
 * per case, centre pixel read back with glReadPixels.
 *   clear     glClear to the colour (no draw)
 *   const     float vec2 quad, colour constant in the fragment shader
 *   uniform   float vec2 quad, colour from a vec4 uniform (glamor's solid fill colour)
 *   short     GL_SHORT vec2 quad (vertex rate), uniform colour
 *   inst      glamor_rects.c layout: GL_SHORT xy + GL_UNSIGNED_SHORT wh per instance (divisor 1),
 *             unit quad generated from gl_VertexID, uniform colour, glDrawArraysInstanced
 * Each case is drawn in red, then green, then blue (a stale-state bug shows as the first colour only).
 * Usage: x8-fill [/dev/dri/renderD128] */
#include <EGL/egl.h>
#include <EGL/eglext.h>
#include <GLES3/gl3.h>
#include <gbm.h>
#include <fcntl.h>
#include <stdio.h>
#include <string.h>

static GLuint prog(const char *vs, const char *fs)
{
   GLuint p = glCreateProgram(); const char *src[2] = { vs, fs }; GLenum t[2] = { GL_VERTEX_SHADER, GL_FRAGMENT_SHADER };
   for (int i = 0; i < 2; i++) {
      GLuint s = glCreateShader(t[i]); glShaderSource(s, 1, &src[i], NULL); glCompileShader(s);
      GLint ok; glGetShaderiv(s, GL_COMPILE_STATUS, &ok);
      if (!ok) { char l[512]; glGetShaderInfoLog(s, sizeof l, NULL, l); printf("compile: %s\n", l); }
      glAttachShader(p, s);
   }
   glBindAttribLocation(p, 0, "pos"); glBindAttribLocation(p, 1, "size"); glLinkProgram(p);
   GLint ok; glGetProgramiv(p, GL_LINK_STATUS, &ok); if (!ok) printf("link failed\n");
   return p;
}

static const char *FS_CONST = "#version 130\nuniform vec4 col; void main(){ gl_FragColor = vec4(col.x > 0.5 ? 1.0 : 0.0, col.y > 0.5 ? 1.0 : 0.0, col.z > 0.5 ? 1.0 : 0.0, 1.0); }\n";
static const char *FS_UNI = "#version 130\nuniform vec4 col; void main(){ gl_FragColor = col; }\n";
static const char *VS_FLOAT = "#version 130\nin vec2 pos; void main(){ gl_Position = vec4(pos, 0.0, 1.0); }\n";
/* short positions are in pixels of the 64x64 target, as glamor's are */
static const char *VS_SHORT = "#version 130\nin vec2 pos; void main(){ gl_Position = vec4(pos / 32.0 - 1.0, 0.0, 1.0); }\n";
static const char *VS_INST = "#version 130\nin vec2 pos; in vec2 size; void main(){\n"
   " vec2 c = vec2(float(gl_VertexID & 1), float(gl_VertexID >> 1));\n"
   " gl_Position = vec4((pos + c * size) / 32.0 - 1.0, 0.0, 1.0); }\n";

int main(int argc, char **argv)
{
   int fd = open(argc > 1 ? argv[1] : "/dev/dri/renderD128", O_RDWR);
   struct gbm_device *g = gbm_create_device(fd);
   EGLDisplay d = eglGetPlatformDisplay(EGL_PLATFORM_GBM_KHR, g, NULL);
   if (!eglInitialize(d, NULL, NULL)) { printf("eglInitialize failed\n"); return 1; }
   eglBindAPI(EGL_OPENGL_API);
   /* Mesa 25.0.7 refuses EGL_NO_CONFIG_KHR here (EGL_BAD_MATCH); take the first GL-renderable config. */
   EGLint ka[] = { EGL_RENDERABLE_TYPE, EGL_OPENGL_BIT, EGL_SURFACE_TYPE, 0, EGL_NONE }; EGLConfig cf = NULL; EGLint n = 0;
   eglChooseConfig(d, ka, &cf, 1, &n);
   EGLint ca[] = { EGL_NONE };
   EGLContext c = eglCreateContext(d, n ? cf : EGL_NO_CONFIG_KHR, EGL_NO_CONTEXT, ca);
   if (!c || !eglMakeCurrent(d, EGL_NO_SURFACE, EGL_NO_SURFACE, c)) { printf("context failed %04x\n", eglGetError()); return 1; }
   printf("GL_VERSION %s / GLSL %s\n", glGetString(GL_VERSION), glGetString(GL_SHADING_LANGUAGE_VERSION));
   printf("GL_RENDERER %s\n", glGetString(GL_RENDERER));
   GLuint tex, fb; glGenTextures(1, &tex); glBindTexture(GL_TEXTURE_2D, tex);
   glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA8, 64, 64, 0, GL_RGBA, GL_UNSIGNED_BYTE, NULL);
   glGenFramebuffers(1, &fb); glBindFramebuffer(GL_FRAMEBUFFER, fb);
   glFramebufferTexture2D(GL_FRAMEBUFFER, GL_COLOR_ATTACHMENT0, GL_TEXTURE_2D, tex, 0);
   glViewport(0, 0, 64, 64);
   GLuint vao; glGenVertexArrays(1, &vao); glBindVertexArray(vao);
   GLuint vb; glGenBuffers(1, &vb); glBindBuffer(GL_ARRAY_BUFFER, vb);
   GLuint pc = prog(VS_FLOAT, FS_CONST), pu = prog(VS_FLOAT, FS_UNI), ps = prog(VS_SHORT, FS_UNI), pi = prog(VS_INST, FS_UNI);
   static const float fq[] = { -1, -1, 1, -1, -1, 1, 1, 1 };
   static const short sq[] = { 0, 0, 64, 0, 0, 64, 64, 64 };
   static const short ir[] = { 8, 8, 48, 48 };   /* x, y (GL_SHORT); w, h read as GL_UNSIGNED_SHORT */
   static const float col[3][4] = { { 1, 0, 0, 1 }, { 0, 1, 0, 1 }, { 0, 0, 1, 1 } };
   const char *names[] = { "clear", "const", "uniform", "short", "inst" };
   int bad = 0;
   for (int k = 0; k < 5; k++) {
      printf("%-8s", names[k]);
      for (int ci = 0; ci < 3; ci++) {
         const float *f = col[ci];
         glClearColor(0, 0, 0, 0); glClear(GL_COLOR_BUFFER_BIT);
         glDisableVertexAttribArray(0); glDisableVertexAttribArray(1); glVertexAttribDivisor(0, 0); glVertexAttribDivisor(1, 0);
         if (k == 0) { glClearColor(f[0], f[1], f[2], f[3]); glClear(GL_COLOR_BUFFER_BIT); }
         else if (k <= 2) {
            GLuint p = k == 1 ? pc : pu; glUseProgram(p); glUniform4fv(glGetUniformLocation(p, "col"), 1, f);
            glBufferData(GL_ARRAY_BUFFER, sizeof fq, fq, GL_STREAM_DRAW);
            glEnableVertexAttribArray(0); glVertexAttribPointer(0, 2, GL_FLOAT, GL_FALSE, 0, 0);
            glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
         } else if (k == 3) {
            glUseProgram(ps); glUniform4fv(glGetUniformLocation(ps, "col"), 1, f);
            glBufferData(GL_ARRAY_BUFFER, sizeof sq, sq, GL_STREAM_DRAW);
            glEnableVertexAttribArray(0); glVertexAttribPointer(0, 2, GL_SHORT, GL_FALSE, 0, 0);
            glDrawArrays(GL_TRIANGLE_STRIP, 0, 4);
         } else {
            glUseProgram(pi); glUniform4fv(glGetUniformLocation(pi, "col"), 1, f);
            glBufferData(GL_ARRAY_BUFFER, sizeof ir, ir, GL_STREAM_DRAW);
            glEnableVertexAttribArray(0); glVertexAttribDivisor(0, 1); glVertexAttribPointer(0, 2, GL_SHORT, GL_FALSE, 8, (void *)0);
            glEnableVertexAttribArray(1); glVertexAttribDivisor(1, 1); glVertexAttribPointer(1, 2, GL_UNSIGNED_SHORT, GL_FALSE, 8, (void *)4);
            glDrawArraysInstanced(GL_TRIANGLE_STRIP, 0, 4, 1);
         }
         unsigned char px[4] = { 0 }; glReadPixels(32, 32, 1, 1, GL_RGBA, GL_UNSIGNED_BYTE, px);
         int ok = px[0] == (f[0] ? 255 : 0) && px[1] == (f[1] ? 255 : 0) && px[2] == (f[2] ? 255 : 0);
         bad += !ok; printf("  %02x%02x%02x%02x %s", px[0], px[1], px[2], px[3], ok ? "ok  " : "BAD ");
      }
      printf("  glError %04x\n", glGetError());
   }
   printf("RESULT %s (%d of 15 bad)\n", bad ? "FAIL" : "PASS", bad);
   return 0;
}
