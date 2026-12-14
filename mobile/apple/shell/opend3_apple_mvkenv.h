// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#ifdef __cplusplus
extern "C" {
#endif

const char *openD3_Apple_MvkEnvApplied(void);
int openD3_Apple_MvkEnvSet(const char *key, const char *value);
void openD3_Apple_MvkEnvClear(void);

#ifdef __cplusplus
}
#endif
