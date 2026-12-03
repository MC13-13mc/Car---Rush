CAR RUSH - CLOUD APK BUILD PROJECT

This folder is prepared for a GitHub Actions cloud build from a phone.
It is NOT itself an APK.

PROJECT FILES
- main.py
- buildozer.spec
- assets/*.wav
- .github/workflows/android.yml

PHONE WORKFLOW
1. Extract this ZIP on your phone.
2. On github.com, create a NEW PUBLIC repository named car-rush.
3. Upload the project files to the repository, preserving the assets folder.
4. Make sure .github/workflows/android.yml is in exactly that path.
5. Open the repository's Actions tab.
6. Select "Build CAR RUSH APK" and press "Run workflow".
7. Wait for the job to finish. If successful, open the run and download
   the CAR-RUSH-APK artifact. Extract the downloaded artifact ZIP to get
   the APK.

IMPORTANT COMPATIBILITY NOTE
CAR RUSH uses Pygame. Android packaging of Pygame through python-for-android
can be more complicated than packaging a Kivy app, and a successful cloud
workflow is not guaranteed. The Pygame recipe/build/runtime compatibility
must be confirmed by the build logs and then tested on a real phone.
If the build fails, share the error log (not your GitHub password or private
tokens) so the project configuration can be adjusted.

Keep the audio files inside assets/. Do not upload your GitHub password,
access tokens, or other secrets into the repository.
