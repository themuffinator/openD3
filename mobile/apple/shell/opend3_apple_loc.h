// Copyright (C) 2026 DarkMatter Productions. GPL-3.0-or-later.
#pragma once

#ifdef __OBJC__
#import <Foundation/Foundation.h>
NSString *openD3_Apple_Localized(NSString *key);
#define openD3_L(key) openD3_Apple_Localized(key)
#endif

#ifdef __cplusplus
extern "C" {
#endif

const char *openD3_Apple_LocalizedCString(const char *key);

#ifdef __cplusplus
}
#endif
