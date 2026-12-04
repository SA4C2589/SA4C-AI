# Custom Skills

এখানে নতুন JSON skill upload করো। APK build-এর সময় এই ফোল্ডারের JSON app-এর সঙ্গে যাবে।

Example `hello.json`:
```json
{
  "name": "Greeting Program",
  "triggers": ["greeting", "হ্যালো", "hello program"],
  "response": "name = input('Name: ')\nprint(f'Hello, {name}!')"
}
```

JSON file-এর `triggers`-এ keyword এবং `response`-এ শেখানো উত্তর/code রাখো। ভুল JSON হলে skill skip হবে।
