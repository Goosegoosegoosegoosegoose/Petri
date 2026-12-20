#!/bin/bash
# Runs on a Mac (GitHub's): tests the app on a simulated iPad, then makes Petri.ipa.
# Everything worth keeping goes into app/out.   build.sh [iPadOS version to test on]
set -o pipefail
cd "$(dirname "$0")"; rm -rf out; mkdir -p out
python3 ../web/build.py
which xcodegen >/dev/null || brew install xcodegen
xcodebuild -version | tee out/versions.txt
xcodegen generate || exit 1

ID=$(xcrun simctl list devices available -j | python3 -c "
import json,sys
d=[(k,x) for k,v in sorted(json.load(sys.stdin)['devices'].items()) if 'iOS' in k for x in v if 'iPad' in x['name']]
want='$1'.replace('.','-')
k,x=[i for i in d if want in ('','newest') or 'iOS-'+want in i[0]][-1]
open('out/versions.txt','a').write(x['name']+' '+k.split('.')[-1]+'\\n'); print(x['udid'])")
xcrun simctl boot "$ID"; xcrun simctl bootstatus "$ID" -b
xcodebuild test -project Petri.xcodeproj -scheme Petri -destination "id=$ID" -derivedDataPath build CODE_SIGN_IDENTITY=- > out/test.log 2>&1 &
JOB=$!
seen=0
while kill -0 $JOB 2>/dev/null; do
  while IFS= read -r line; do
    n=$(grep -a "PICTURE" out/test.log | sed 's/.*PICTURE //' | awk '!s[$0]++' | sed -n "$((seen + 1))p")
    [ -n "$n" ] && { sleep 2; xcrun simctl io "$ID" screenshot "out/$n.png" >/dev/null 2>&1; seen=$((seen + 1)); }
  done <<< "x"
  sleep 1
done
wait $JOB; TEST=$?
grep -aE "error:|Test Case|TEST (SUCC|FAIL)|BUILD|Petri page" out/test.log | tail -60 > out/summary.txt
cat out/summary.txt

# The file for the iPad. Signed with no account: the tool that installs it signs it again.
xcodebuild build -project Petri.xcodeproj -target Petri -configuration Release -sdk iphoneos SYMROOT="$PWD/build/ipa" \
  CODE_SIGNING_ALLOWED=NO CODE_SIGNING_REQUIRED=NO > out/ipa.log 2>&1; IPA=$?
APP=build/ipa/Release-iphoneos/Petri.app
if [ $IPA = 0 ]; then
  codesign -f -s - "$APP/PlugIns/PetriAU.appex" && codesign -f -s - "$APP"
  mkdir -p build/Payload; cp -R "$APP" build/Payload/; (cd build && zip -qry ../out/Petri.ipa Payload)
  find "$APP" -type f | sed "s#$APP/##" > out/contents.txt
else grep -a "error" out/ipa.log | head -30 | tee -a out/summary.txt; fi
echo "test $TEST, ipa $IPA" | tee -a out/summary.txt
exit $((TEST + IPA))
