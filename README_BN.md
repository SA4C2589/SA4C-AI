# SA4C Python Master AI — GitHub Upload Ready

এই প্রজেক্টটি Android-এর জন্য একটি offline, rule-based Python helper prototype। এটি Hermes-inspired memory/skill workflow ব্যবহার করে; এটি Hermes Agent বা কোনো বড় neural AI model নয়।

## শুধু একবার যা করতে হবে
1. এই ZIP extract করুন।
2. ZIP-এর ভেতরের `SA4C_Python_Master_AI_READY` ফোল্ডারের **ভেতরের সব ফাইল ও ফোল্ডার** আপনার GitHub repository-র root-এ upload করুন।
3. `.github/workflows/android.yml`-সহ hidden `.github` ফোল্ডারটি অবশ্যই upload হয়েছে নিশ্চিত করুন।
4. `main` বা অন্য যেকোনো branch-এ commit/push হলেই Actions workflow চলবে। আলাদা Conda/Python setup লাগবে না।

## APK কোথায় পাবেন
GitHub repository → Actions → সর্বশেষ সফল `Build Android APK` run → Artifacts → `SA4C-Python-Master-AI-debug-APK` download।

## Extension
- JSON skills: `app/src/main/python/custom_skills/`
- Markdown/TXT knowledge: `app/src/main/python/knowledge/inbox/`

নতুন skill/knowledge যোগ করলে নতুন APK build করে install করতে হবে। আগে ইনস্টল করা APK নিজে থেকে GitHub-এর ফাইল পাবে না।

## গুরুত্বপূর্ণ সীমাবদ্ধতা
- App সম্পূর্ণ offline; কোনো API key, account বা downloaded AI model লাগে না।
- এটি neural model নয়, তাই ChatGPT/Gemini-এর মতো যেকোনো প্রশ্নের উত্তর দিতে পারবে না।
- Learning Feedback ডিভাইসের private app storage-এ SQLite memory/skill হিসেবে জমা হয়; এটি model weights train করে না।
- App-এর Python code analysis শুধু AST দিয়ে syntax/structure দেখে; user code execute করে না।
- App uninstall করলে private memory মুছে যেতে পারে।

## Build configuration
JDK 17, Gradle 8.9, Android Gradle Plugin 8.7.3, Kotlin 2.0.21, Chaquopy 16.1.0, Python 3.10, compileSdk 35।
