// SPDX-License-Identifier: Apache-2.0
#include <jni.h>

// In CP3A.261005.005 R8 inlined both field assignments and removed the constructor.
extern "C" JNIEXPORT jobject JNICALL
Java_org_resurrectedremix_pixel_haptics_PixelHaptics_allocateService(
        JNIEnv* env, jclass, jclass service) {
    return env->AllocObject(service);
}
