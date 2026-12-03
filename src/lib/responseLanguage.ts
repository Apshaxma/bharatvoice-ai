import type { Turn } from "./localDialogue";

type Copy = {
  weather: string;
  today: string;
  tomorrow: string;
  approval: string;
  approved: string;
  cancel: string;
  missingCity: string;
  missingRoute: string;
  missingDestination: string;
  noApproval: string;
  unsupported: string;
};
const copy: Record<string, Copy> = {
  hi: {
    weather: "सिम्युलेटेड मौसम",
    today: "आज",
    tomorrow: "कल",
    approval: "इस मार्ग पर कैब का सिम्युलेशन स्वीकार करें?",
    approved: "सिम्युलेशन पूरा हुआ। असली कैब बुक नहीं हुई।",
    cancel: "रद्द किया गया। कोई कैब बुक नहीं हुई।",
    missingCity: "किस शहर का मौसम चाहिए?",
    missingRoute: "पिकअप और गंतव्य कौन से हैं?",
    missingDestination: "गंतव्य कौन सा है?",
    noApproval: "कोई सिम्युलेशन स्वीकृति के लिए लंबित नहीं है।",
    unsupported: "यह ऑफलाइन सहायक केवल मौसम और कैब के सिम्युलेशन देता है।",
  },
  mr: {
    weather: "काल्पनिक हवामान",
    today: "आज",
    tomorrow: "उद्या",
    approval: "या मार्गासाठी कॅबचे सिम्युलेशन मंजूर करायचे का?",
    approved: "सिम्युलेशन पूर्ण झाले. खरी कॅब बुक झालेली नाही.",
    cancel: "रद्द केले. कॅब बुक झालेली नाही.",
    missingCity: "कोणत्या शहराचे हवामान हवे आहे?",
    missingRoute: "कुठून निघायचे आणि कुठे जायचे?",
    missingDestination: "कुठे जायचे आहे?",
    noApproval: "मंजुरीसाठी सिम्युलेशन प्रलंबित नाही.",
    unsupported: "हा ऑफलाइन सहाय्यक हवामान आणि कॅबचे सिम्युलेशन देतो.",
  },
  ta: {
    weather: "மாதிரி வானிலை",
    today: "இன்று",
    tomorrow: "நாளை",
    approval: "இந்த வழித்தடத்திற்கான மாதிரி டாக்ஸி கோரிக்கையை ஏற்கவா?",
    approved:
      "மாதிரி கோரிக்கை முடிந்தது. உண்மையான டாக்ஸி முன்பதிவு செய்யப்படவில்லை.",
    cancel: "ரத்து செய்யப்பட்டது. டாக்ஸி முன்பதிவு செய்யப்படவில்லை.",
    missingCity: "எந்த நகரத்தின் வானிலை வேண்டும்?",
    missingRoute: "எங்கிருந்து எங்கு செல்ல வேண்டும்?",
    missingDestination: "எங்கு செல்ல வேண்டும்?",
    noApproval: "ஒப்புதலுக்காக எந்தக் கோரிக்கையும் இல்லை.",
    unsupported:
      "இந்த உதவியாளர் மாதிரி வானிலை மற்றும் டாக்ஸி கோரிக்கைகளை ஆதரிக்கிறது.",
  },
};
export function localize(turn: Turn, lang: string): string {
  const c = copy[lang];
  if (!c) return turn.text;
  const s = turn.state;
  switch (turn.intent) {
    case "weather":
      return [
        c.weather,
        s.city,
        s.date === "tomorrow" ? c.tomorrow : c.today,
        "26 °C",
      ].join(" · ");
    case "approval":
      return s.pickup + " → " + s.destination + " · " + c.approval;
    case "simulate":
      return c.approved;
    case "cancel":
      return c.cancel;
    case "clarify":
      return s.topic === "weather"
        ? c.missingCity
        : s.topic === "cab"
          ? s.pickup
            ? c.missingDestination
            : c.missingRoute
          : c.noApproval;
    default:
      return c.unsupported;
  }
}
