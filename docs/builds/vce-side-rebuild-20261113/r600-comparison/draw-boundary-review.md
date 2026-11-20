# Triangle boundary review

Pinned source: mesa-array-color-20261113-001, then isolated mesa-const-upload-20261113-001 candidate on R730.

| Boundary | Source | Contract/result |
|---|---|---|
| Descriptor upload | si_descriptors.c:147 | util_memcpy_cpu_to_le32, CPU list remains native |
| User uniform upload | si_descriptors.c:1134 | si_upload_const_buffer serializes LE32 |
| Resource uniform binding | si_descriptors.c:1172 | Already allocated resource bound without another serialization |
| State tracker real constbuf0 | st_atom_constbuf.c:122-147 | Allocates mapped storage, memcpy of native parameters and native state writes; bypasses user uploader |
| Real-buffer preference | si_get.c:1314 | Unconditional true selects bypass |
| Native vertex fetch | si_state.c:4553 + si_nir_lower_vs_inputs.c:231-270 | Open-coded scalar loads then native-byte decode; descriptor stays separate |

Physical constant-red fragment with unchanged float2 vertex buffer passes (constant-fragment-array-001), whereas identical geometry with uniform fragment colour fails (rgb-array-color-001). No GPU faults/timeouts. Procedural GL ES3 control could not create context; skipped, no GPU conclusion.

Candidate: disable prefer_real_buffer_in_constbuf0 on BE only, routing state tracker through native user-buffer upload where RadeonSI already serializes LE32. State and application uniform parameter values remain native for inlining. Do not swap native shader keys, do not convert already-bound resources indiscriminately. GCC14 build and offline shader/compiler/loader gates passed. Physical uniform acceptance pending.


## Physical uniform acceptance

Exact original RGB uniform fixture now PASS under /opt/tabor-const-upload-20261113, kernel016. Three full-frame RGB+alpha probes pass; exit0, no controller timeout/GPU fault. Six compute IB publication checks pass. Same geometry/fixture was all-zero under prior array-colour-only runtime. Evidence ../rgb-const-upload-001/. Shared BE cap correction routes state-tracker parameters through existing LE32 uploader. Visible cube trial follows separately.
