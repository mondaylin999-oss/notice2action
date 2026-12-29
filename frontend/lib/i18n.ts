import type { Language } from "@/types";

const dictionary = {
  en: {
    tagline: "Turn complicated documents into clear actions.",
    overview: "Overview",
    documents: "My Documents",
    actions: "Action Center",
    deadlines: "Deadlines",
    assistant: "AI Assistant",
    settings: "Settings",
    upload: "Upload document",
    demoBanner: "Demo mode is active. Results come from local extraction and grounded retrieval, not live AI.",
    liveBanner: "Live AI analysis is enabled.",
  },
  my: {
    tagline: "ရှုပ်ထွေးသော စာရွက်စာတမ်းများကို ရှင်းလင်းသော လုပ်ဆောင်ချက်များအဖြစ် ပြောင်းပါ။",
    overview: "ခြုံငုံသုံးသပ်ချက်",
    documents: "ကျွန်ုပ်၏ စာရွက်စာတမ်းများ",
    actions: "လုပ်ဆောင်ချက်စင်တာ",
    deadlines: "နောက်ဆုံးရက်များ",
    assistant: "AI လက်ထောက်",
    settings: "ဆက်တင်များ",
    upload: "စာရွက်စာတမ်း တင်ရန်",
    demoBanner: "Demo mode ဖွင့်ထားသည်။ ရလဒ်များသည် တိုက်ရိုက် AI မဟုတ်ဘဲ ဒေသတွင်း ထုတ်ယူမှုမှ ရရှိခြင်းဖြစ်သည်။",
    liveBanner: "တိုက်ရိုက် AI ခွဲခြမ်းစိတ်ဖြာမှု ဖွင့်ထားသည်။",
  },
} as const;

export function t(language: Language, key: keyof (typeof dictionary)["en"]) {
  return dictionary[language][key];
}
