# unity-app

This folder will hold the Unity project for the Quest 3 splat viewer.

It's currently empty because creating a Unity project requires the Unity Hub GUI installer
(can't be scripted headlessly). To set it up:

1. Install Unity Hub: https://unity.com/download
2. In Unity Hub, install **Unity 2022 LTS** with the **Android Build Support** module
   (includes Android SDK/NDK + OpenJDK)
3. In Unity Hub, create a new **3D (URP)** project with this exact folder
   (`unity-app/`) as its location
4. Follow the rest of `docs/PLAN.md` Phase 0/1 to add the Meta XR SDK, OpenXR, and the
   UnityGaussianSplatting renderer

See [../docs/PLAN.md](../docs/PLAN.md) for the full plan.
