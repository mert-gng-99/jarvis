import random
import logging

logger = logging.getLogger("jarvis.roast")



ROAST_TEMPLATES = [
    "{name} o kadar sıkıcı ki, uyku hapı bile ondan ilham alıyor.",
    "{name} aynaya baktığında, ayna özür diliyor.",
    "{name} zeka küpü değil, küp bile değil, düz bir çizgi.",
    "Google'a '{name} neden böyle' yazsan, Google bile 'bilmiyorum ama üzgünüm' der.",
    "{name} odaya girince WiFi bile kendini kapatıyor.",
    "{name} esprilerini duyunca saat bile durur, gülmekten değil, acıdan.",
    "{name} o kadar yavaş ki, internet explorer ona 'abi sen git ben yetişirim' diyor.",
    "Yapay zeka bile {name}'i analiz edince 'bu da ne ya' dedi, resetledi kendini.",
    "{name} o kadar boş ki, NASA onu uzay boşluğu olarak sınıflandırdı.",
    "{name} karizmasını kazı kazı bitiremedim, çünkü hiç yokmuş.",
    "{name}'in beyni fabrika ayarlarında, ama fabrika iflas etmiş.",
    "{name} gruba girince sessizlik bile 'ben gidiyorum' dedi.",
    "Siri, Alexa, Cortana… hiçbiri {name}'e cevap vermek istemiyor.",
    "{name}'in karakteri o kadar düz ki, EKG cihazı bip bile vermiyor.",
    "{name} sosyal medyada paylaşım yapsa, algoritma bile 'bunu kimse görmesin' diyor.",
    "{name} CV'sini gönderince, yapay zeka bile 'bu gerçek olamaz' diye hata verdi.",
    "Dinazorlar bile {name}'den daha güncel bilgiye sahipti.",
    "{name} o kadar tatsız ki, yemek bile onun yanında lezzetli hissediyor kendini.",
    "{name}'le muhabbet etmek, şarj %1'deyken telefon kullanmak gibi: her an bitebilir.",
    "{name}'in espri anlayışı, Windows Vista kadar stabil.",
    "Birileri {name}'e 'sen çok özelsin' demiş, ama özel eğitim anlamında.",
    "{name} koşmaya başlasa, depremi {name} çıkardı sanırlar.",
    "{name}'in karizması geç kalmadı, hiç gelmedi.",
    "{name} o kadar unutulmuş ki, hatıra defteri bile onu sildi.",
    "{name} motivasyon konuşması yapsa, herkes pes eder.",
    "ChatGPT bile {name}'e 'sana yardım edemem, başka sorular?' diyor.",
    "{name}'in IQ'su oda sıcaklığıyla yarışıyor, ama oda soğuk.",
    "{name} fotoğraf çekilince, kamera bile 'lens kapağı açık mı' diye soruyor.",
    "{name} o kadar şanssız ki, şans oyununda bile şans ondan kaçıyor.",
    "{name}'le vakit geçirmek, reklamsız YouTube'dan daha pahalı ve daha sıkıcı.",
]



def get_roast(name: str) -> str:

    template = random.choice(ROAST_TEMPLATES)

    roast = template.format(name=name)

    logger.info(f"Roast generated for '{name}': {roast}")

    return roast




def get_multiple_roasts(name: str, count: int = 3) -> list[str]:

    count = min(count, len(ROAST_TEMPLATES))

    templates = random.sample(ROAST_TEMPLATES, count)

    roasts = [t.format(name=name) for t in templates]

    return roasts
