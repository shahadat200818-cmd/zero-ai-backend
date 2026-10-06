import pymupdf

pdf_path = "Charupath_compressed.pdf" # আপনার ফাইলের সঠিক নাম

print("PDF ওপেন করা হচ্ছে...")
doc = pymupdf.open(pdf_path)

print(f"মোট পৃষ্ঠা সংখ্যা: {len(doc)}")

# প্রতিটি পৃষ্ঠা চেক করা
for i in range(len(doc)):
    text = doc[i].get_text()
    print(f"পৃষ্ঠা {i+1}: টেক্সটের দৈর্ঘ্য = {len(text)}")
    if len(text) > 0:
        # যদি টেক্সট থাকে, প্রথম ৫০ অক্ষর দেখাও
        print(f"   প্রিভিউ: {text[:50]}...")