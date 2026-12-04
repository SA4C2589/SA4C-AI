# SA4C Python Master AI — Hermes-inspired update

এটি Hermes Agent-এর learning-loop ধারণা থেকে অনুপ্রাণিত একটি ছোট, সম্পূর্ণ অফলাইন Android Python assistant prototype। এটি Hermes-এর official code/model নয়।

## কীভাবে শেখে
- কাজের পর **Learning Feedback**-এ সঠিক সমাধান দিলে সেটি Android app-এর private storage-এ SQLite memory হিসেবে জমা হয়।
- পরেরবার কাছাকাছি প্রশ্ন এলে আগের সংরক্ষিত সমাধান দেখায়।
- সংশোধন থেকে একটি reusable skill record তৈরি হয়।
- JSON skills ও Markdown/TXT knowledge files APK-তে যোগ করা যায়।

**সীমাবদ্ধতা:** এটি Neural Network-এর weights train করে না। কোনো model/API নেই বলে নিজে থেকে নতুন সাধারণ বুদ্ধিমত্তা অর্জন করতে পারে না। এটি verified examples, memory এবং reusable skills দিয়ে আচরণ উন্নত করে। Similarity matching সরল; সবসময় সঠিক মিল নাও পেতে পারে।

## নিয়মিত নতুন code/knowledge যোগ করার ফোল্ডার
1. `app/src/main/python/custom_skills/` — নতুন JSON skill (trigger + response/code)
2. `app/src/main/python/knowledge/inbox/` — `.md` / `.txt` reference notes
3. `app/src/main/python/assistant.py` — মূল agent engine উন্নত করতে
4. `app/src/main/java/com/sa4c/pythonmasterai/MainActivity.kt` — Android UI উন্নত করতে

নতুন ফাইল GitHub repository-তে push করলে নতুন APK build-এ অন্তর্ভুক্ত হবে। ইতিমধ্যে ইনস্টল করা APK নিজে থেকে GitHub-এর নতুন ফাইল পাবে না; নতুন APK build/install করতে হবে।

## GitHub Actions Build
1. ZIP extract করে GitHub repository-তে সব ফাইল upload/push করো।
2. GitHub → Actions → **Build Android APK**।
3. **Run workflow** চাপো অথবা main/master-এ push করো।
4. Artifacts থেকে `SA4C-Python-Master-AI-debug-apk` download করো।

প্রথম build-এ GitHub Actions internet দিয়ে Android/Gradle/Python build dependencies আনবে। Install হওয়ার পর app-এর assistant, memory ও skills offline কাজ করে।

## নিরাপত্তা ও ডেটা
- App-এর runtime-এ network permission নেই।
- User feedback private app storage-এ থাকে; app uninstall করলে Android-এর app data মুছে যেতে পারে।
- Knowledge `.md/.txt` হিসেবে পড়া হয়; সেগুলো execute হয় না।
- JSON skills শুধু text response/code template দেয়; স্বয়ংক্রিয়ভাবে Python code চালায় না।
- Assistant submitted Python code execute করে না; syntax tree বিশ্লেষণ করে।
