import json
TAG="Stay tuned for one tech dose which makes you smarter every day!"
S=[
("HOOK","Chai ke saath mujhe pasand hai... Aap kya bharoge? Aur AI kya bharega?","चाय के साथ मुझे पसंद है... आप क्या भरोगे? और एआई क्या भरेगा?"),
("BIG IDEA","Asal mein yeh ek zabardast agla-word andaaza machine hai.","असल में ये एक ज़बरदस्त अगला-वर्ड अंदाज़ा मशीन है।"),
("ONE BY ONE","AI poora jawab ek saath nahi likhta. Ek tukda, phir agla.","एआई पूरा जवाब एक साथ नहीं लिखता। एक टुकड़ा, फिर अगला।"),
("TOKENS","Pehle sentence kat-ta hai chhote tukdon mein. Inhe tokens kehte hain.","पहले सेंटेंस कटता है छोटे टुकड़ों में। इन्हें टोकन्स कहते हैं।"),
("NUMBERS","Phir har tukda ban jaata hai numbers. Computer ko yahi samajh aata hai.","फिर हर टुकड़ा बन जाता है नंबर्स। कंप्यूटर को यही समझ आता है।"),
("WORD MAP","Milte-julte shabd paas rehte hain: chai aur coffee padosi! Cricket door, kyunki matlab alag.","मिलते-जुलते शब्द पास रहते हैं: चाय और कॉफ़ी पड़ोसी! क्रिकेट दूर, क्योंकि मतलब अलग।"),
("ATTENTION","Ab attention: kaunsa word sabse zaroori? Yahan, chai! Jitni moti line, utna zyada dhyan.","अब अटेंशन: कौनसा वर्ड सबसे ज़रूरी? यहाँ, चाय! जितनी मोटी लाइन, उतना ज़्यादा ध्यान।"),
("SUBSCRIBE","Ruko! Aisi tech aasaan bhasha mein chahiye? Techydosehub ko subscribe karo!","रुको! ऐसी टेक आसान भाषा में चाहिए? टेकीडोज़हब को सब्सक्राइब करो!"),
("LAYERS","Yeh signal dher saari layers se guzarta hai. Har floor par samajh behtar.","ये सिग्नल ढेर सारी लेयर्स से गुज़रता है। हर फ़्लोर पर समझ बेहतर।"),
("THE RACE","Phir har word ko chance milta hai. Biscuit aage, cement bahar!","फिर हर वर्ड को चांस मिलता है। बिस्किट आगे, सीमेंट बाहर!"),
("LUCKY SPIN","Har baar number one nahi jeetta. Thoda luck, isliye jawab badalta hai.","हर बार नंबर वन नहीं जीतता। थोड़ा लक, इसलिए जवाब बदलता है।"),
("TRAINING","Yeh seekha kahan se? Bahut saara text padhkar, andaaza sudhaarte hue.","ये सीखा कहाँ से? बहुत सारा टेक्स्ट पढ़कर, अंदाज़ा सुधारते हुए।"),
("HUMAN HELP","Phir insaano ke feedback se sikhaya gaya ki achha jawab kaisa hota hai.","फिर इंसानों के फ़ीडबैक से सिखाया गया कि अच्छा जवाब कैसा होता है।"),
("THE LOOP","Chuna hua word jud gaya, aur sab kuch phir se. Jawab taiyaar!","चुना हुआ वर्ड जुड़ गया, और सब कुछ फिर से। जवाब तैयार!"),
("SPEED","Itna saara kaam har tukde ke liye, aur ek second mein kai tukde!","इतना सारा काम हर टुकड़े के लिए, और एक सेकंड में कई टुकड़े!"),
("TWIST","Par yaad rakho: confident lagna, sahi hona nahi. Zaroori baat check karo.","पर याद रखो: कॉन्फ़िडेंट लगना, सही होना नहीं। ज़रूरी बात चेक करो।"),
("TAGLINE",TAG,TAG),
]
out=[{"id":i+1,"name":n,"text":t,"tts":v} for i,(n,t,v) in enumerate(S)]
print("chars",sum(len(s["tts"]) for s in out),"mismatch",[s["id"] for s in out if len(s["text"].split())!=len(s["tts"].split())])
json.dump(out,open("scenes.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
