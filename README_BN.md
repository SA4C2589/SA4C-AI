# SA4C Python Master AI

## GitHub-এ আপলোড
ZIP Extract করে ভেতরের সব ফাইল ও `.github` ফোল্ডার Repository-এর Root-এ আপলোড করুন। এরপর Commit করলেই `Build Android APK` workflow চলবে। চাইলে Actions → Build Android APK → Run workflow থেকেও চালাতে পারবেন।

## Build configuration
- JDK 17
- Gradle 8.9
- Android Gradle Plugin 8.7.3
- Chaquopy 17.2.0 (Python 3.10; build runner-এও Python 3.10)
- minSdk 24
- ABI: arm64-v8a, x86_64
- Python 3.10

## নিজের জ্ঞান যোগ
- Skill: `app/src/main/python/custom_skills/*.json`
- Knowledge: `app/src/main/python/knowledge/inbox/*.md` অথবা `*.txt`
ফাইল যোগ/পরিবর্তনের পর নতুন APK build করতে হবে।

## সীমাবদ্ধতা
মেমোরি Android-এর private app storage-এ থাকে।

এটি সম্পূর্ণ অফলাইন, নিয়মভিত্তিক Python সহায়ক; বড় neural AI model নয়। এটি feedback SQLite-এ সংরক্ষণ করে এবং পরবর্তী সময়ে কাছাকাছি প্রশ্নে তা ব্যবহার করে। অ্যাপের ভেতরে লেখা user code execute করে না; শুধু syntax parse করে। অ্যাপ uninstall করলে private app data মুছে যেতে পারে।
