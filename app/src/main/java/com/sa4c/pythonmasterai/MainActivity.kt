package com.sa4c.pythonmasterai

import android.app.Activity
import android.os.Bundle
import android.view.Gravity
import android.view.View
import android.widget.*
import com.chaquo.python.Python
import com.chaquo.python.android.AndroidPlatform

class MainActivity : Activity() {
    private lateinit var output: TextView
    private lateinit var prompt: EditText
    private lateinit var feedback: EditText
    private lateinit var mode: Spinner

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        if (!Python.isStarted()) Python.start(AndroidPlatform(this))

        val scroll = ScrollView(this)
        val page = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(24, 28, 24, 24)
            setBackgroundColor(0xFF101426.toInt())
        }
        scroll.addView(page)

        fun text(value: String, size: Float, color: Int = 0xFFFFFFFF.toInt()): TextView =
            TextView(this).apply {
                this.text = value
                textSize = size
                setTextColor(color)
            }

        page.addView(text("SA4C Python Master AI", 24f))
        page.addView(text("Offline Python assistant • DREAM • LEARN • HACK • GROW", 13f, 0xFFB9C4E8.toInt()))
        page.addView(space())

        mode = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                listOf("Python শেখা", "কোড বিশ্লেষণ", "সমস্যার সমাধান"))
        }
        page.addView(mode)
        prompt = EditText(this).apply {
            hint = "প্রশ্ন বা Python কোড লিখুন"
            setTextColor(0xFFFFFFFF.toInt())
            setHintTextColor(0xFF9AA6C8.toInt())
            minLines = 4
            gravity = Gravity.TOP
            setBackgroundColor(0xFF202944.toInt())
        }
        page.addView(prompt, matchWrap())
        val ask = Button(this).apply {
            text = "বিশ্লেষণ করুন"
            setOnClickListener { runAssistant() }
        }
        page.addView(ask, matchWrap())
        output = text("উত্তর এখানে দেখানো হবে।", 15f, 0xFFE2E8FF.toInt())
        output.setPadding(0, 18, 0, 18)
        page.addView(output)
        page.addView(text("উত্তর সংশোধন / নতুন জ্ঞান যোগ করুন", 17f))
        feedback = EditText(this).apply {
            hint = "সঠিক উত্তর বা শেখানো তথ্য লিখুন"
            setTextColor(0xFFFFFFFF.toInt())
            setHintTextColor(0xFF9AA6C8.toInt())
            minLines = 3
            gravity = Gravity.TOP
            setBackgroundColor(0xFF202944.toInt())
        }
        page.addView(feedback, matchWrap())
        page.addView(Button(this).apply {
            text = "মেমোরিতে সংরক্ষণ"
            setOnClickListener { saveFeedback() }
        }, matchWrap())
        page.addView(text("নিজস্ব Skills: app/src/main/python/custom_skills/ • Knowledge: knowledge/inbox/", 12f, 0xFF9AA6C8.toInt()))
        setContentView(scroll)
    }

    private fun space(): View = View(this).apply { layoutParams = LinearLayout.LayoutParams(1, 20) }
    private fun matchWrap() = LinearLayout.LayoutParams(LinearLayout.LayoutParams.MATCH_PARENT, LinearLayout.LayoutParams.WRAP_CONTENT)

    private fun runAssistant() {
        val q = prompt.text.toString().trim()
        if (q.isEmpty()) { output.text = "আগে প্রশ্ন বা কোড লিখুন।"; return }
        try {
            val py = Python.getInstance().getModule("assistant")
            val result = py.callAttr("respond", q, mode.selectedItemPosition, filesDir.absolutePath).toString()
            output.text = result
        } catch (e: Exception) {
            output.text = "ত্রুটি: ${e.message}"
        }
    }

    private fun saveFeedback() {
        val q = prompt.text.toString().trim()
        val a = feedback.text.toString().trim()
        if (q.isEmpty() || a.isEmpty()) {
            Toast.makeText(this, "প্রশ্ন ও সংশোধিত উত্তর দুটিই লিখুন", Toast.LENGTH_SHORT).show()
            return
        }
        try {
            Python.getInstance().getModule("assistant").callAttr("learn", q, a, filesDir.absolutePath)
            feedback.setText("")
            Toast.makeText(this, "লোকাল মেমোরিতে সংরক্ষিত হয়েছে", Toast.LENGTH_SHORT).show()
        } catch (e: Exception) {
            Toast.makeText(this, "সংরক্ষণ হয়নি: ${e.message}", Toast.LENGTH_LONG).show()
        }
    }
}
