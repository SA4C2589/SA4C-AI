package com.sa4c.pythonmasterai

import android.app.Activity
import android.os.Bundle
import android.graphics.Typeface
import android.view.Gravity
import android.widget.*
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class MainActivity : Activity() {
    private lateinit var prompt: EditText
    private lateinit var correction: EditText
    private lateinit var answer: TextView
    private lateinit var mode: Spinner
    private var lastPrompt = ""
    private var lastAnswer = ""

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))
        buildUi()
        answer.text = "স্বাগতম! SA4C-এর অফলাইন Python Agent প্রস্তুত।"
    }

    private fun buildUi() {
        val scroll = ScrollView(this)
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(18, 22, 18, 24)
            setBackgroundColor(0xFF0B1020.toInt())
        }

        page.addView(label("SA4C Python Master AI", 25, 0xFF7DD3FC.toInt(), true), lp())
        page.addView(label("HERMES-INSPIRED • OFFLINE • LEARNING LOOP", 11, 0xFFB8C4D9.toInt()), lp())

        mode = Spinner(this)
        mode.adapter = ArrayAdapter(
            this,
            android.R.layout.simple_spinner_dropdown_item,
            arrayOf("Agent Mode", "Python কোড তৈরি", "কোড ব্যাখ্যা", "Debug / ভুল খোঁজা", "শেখার উদাহরণ", "Memory / Skills দেখুন")
        )
        page.addView(mode, lp())

        prompt = edit("কাজ বা Python code লিখুন...", 5)
        page.addView(prompt, lp())
        page.addView(Button(this).apply {
            text = "কাজ সম্পন্ন করুন"
            setOnClickListener { runAgent() }
        }, lp())

        page.addView(label("Agent-এর উত্তর", 18, 0xFF7DD3FC.toInt(), true), lp())
        answer = TextView(this).apply {
            textSize = 14f
            setTextColor(0xFFE5EAF5.toInt())
            setPadding(14, 14, 14, 14)
            setBackgroundColor(0xFF182238.toInt())
            setTextIsSelectable(true)
        }
        page.addView(answer, lp())

        page.addView(label("Learning Feedback", 18, 0xFF7DD3FC.toInt(), true), lp())
        page.addView(label(
            "উত্তর ভুল হলে সঠিক সমাধান বা শেখার নিয়ম এখানে দিন। এটি ডিভাইসের লোকাল Memory/Skill-এ সংরক্ষিত হবে।",
            12, 0xFFB8C4D9.toInt()
        ), lp())
        correction = edit("সঠিক উত্তর / সংশোধিত code / শেখার নিয়ম...", 4)
        page.addView(correction, lp())
        page.addView(Button(this).apply {
            text = "সংশোধনটি মনে রাখুন"
            setOnClickListener { saveFeedback() }
        }, lp())
        page.addView(Button(this).apply {
            text = "Memory ও Skills পরিসংখ্যান"
            setOnClickListener {
                mode.setSelection(5)
                prompt.setText("show memory")
                runAgent()
            }
        }, lp())

        page.addView(label("Developer Extension Folder", 16, 0xFF7DD3FC.toInt(), true), lp())
        page.addView(label(
            "JSON Skill: app/src/main/python/custom_skills/ । জ্ঞানভিত্তিক নোট: app/src/main/python/knowledge/inbox/ । ফাইল যোগ করার পর নতুন APK build করতে হবে।",
            12, 0xFFB8C4D9.toInt()
        ), lp())
        page.addView(label("Presented by MD. Liton Islam • SA4C", 11, 0xFF8290A8.toInt()), lp())

        scroll.addView(page)
        setContentView(scroll)
    }

    private fun runAgent() {
        val q = prompt.text.toString().trim()
        if (q.isEmpty()) {
            answer.text = "প্রথমে কাজ বা code লিখুন।"
            return
        }
        lastPrompt = q
        try {
            val py = Python.getInstance().getModule("assistant")
            lastAnswer = py.callAttr("respond", q, mode.selectedItemPosition, filesDir.absolutePath).toString()
            answer.text = lastAnswer
        } catch (e: Exception) {
            answer.text = "Agent error: ${e.message ?: e.javaClass.simpleName}"
        }
    }

    private fun saveFeedback() {
        val fixed = correction.text.toString().trim()
        if (lastPrompt.isEmpty() || fixed.isEmpty()) {
            answer.text = "আগে একটি কাজ দিন, তারপর সঠিক সমাধান লিখুন।"
            return
        }
        try {
            val result = Python.getInstance().getModule("assistant")
                .callAttr("learn", lastPrompt, lastAnswer, fixed, filesDir.absolutePath).toString()
            answer.text = result
            correction.setText("")
        } catch (e: Exception) {
            answer.text = "Memory save error: ${e.message ?: e.javaClass.simpleName}"
        }
    }

    private fun edit(hintText: String, lines: Int) = EditText(this).apply {
        hint = hintText
        setHintTextColor(0xFF8995AA.toInt())
        setTextColor(-1)
        textSize = 14f
        minLines = lines
        gravity = Gravity.TOP
        setPadding(12, 12, 12, 12)
        setBackgroundColor(0xFF182238.toInt())
    }

    private fun label(value: String, size: Int, color: Int, bold: Boolean = false) = TextView(this).apply {
        text = value
        textSize = size.toFloat()
        setTextColor(color)
        gravity = Gravity.CENTER
        if (bold) typeface = Typeface.DEFAULT_BOLD
        setPadding(0, 10, 0, 10)
    }

    private fun lp() = LinearLayout.LayoutParams(
        LinearLayout.LayoutParams.MATCH_PARENT,
        LinearLayout.LayoutParams.WRAP_CONTENT
    ).apply {
        bottomMargin = 8
    }
}
