// Public booking URLs use these IDs. Display order can change independently.
const services=[
 {id:0,group:'local',name:'Coffee or cocktail',duration:'30 min',price:250,note:'Prepaid in full.'},
 {id:1,group:'local',name:'Meet & Greet',duration:'1 hour',price:500},
 {id:2,group:'local',name:'Stay Awhile',duration:'90 min',price:800},
 {id:3,group:'local',name:'The Ideal Rendezvous',duration:'2 hours',price:900},
 {id:4,group:'local',name:'Call Me Baby',duration:'3 hours',price:1400},
 {id:5,group:'local',name:'The Sweet Spot',duration:'4 hours',price:1800},
 {id:6,group:'local',name:'The Real Deal',duration:'6 hours',price:2700},
 {id:7,group:'local',name:'Day Soirée',duration:'8 hours',price:3600},
 {id:8,group:'local',name:'Day to Remember',duration:'14 hours',price:4400},
 {id:9,group:'stay',name:'Overnight',duration:'14 hours',price:4400},
 {id:10,group:'stay',name:'Full Night & Day',duration:'24 hours',price:6000},
 {id:11,group:'stay',name:'Weekend',duration:'48 hours',price:9000},
 {id:12,group:'stay',name:'Three Days',duration:'3 days',price:11000},
 {id:13,group:'stay',name:'Four Days',duration:'4 days',price:13500},
 {id:14,group:'remote',name:'Phone or video call',duration:'1 hour',price:300,location:false},
 {id:15,group:'remote',name:'Texting subscription',duration:'30 days',price:350,location:false,timing:false,note:'For established clients only.'},
 {id:16,group:'travel',name:'Travel inquiry',note:'International visits and travelling together are for established clients.'},
 {id:17,group:'vip',name:'VIP inquiry',location:false,timing:false},
 {id:18,group:'custom',name:'Custom request'}
]
const serviceById=id=>services.find(s=>String(s.id)===String(id))
const optionName=s=>[s.name,s.duration].filter(Boolean).join(' · ')
const priceText=s=>s.price==null?'Quote required':'$'+s.price.toLocaleString('en-CA')
const serviceNote=s=>s.note||(s.group==='local'||s.group==='stay'?'Edmonton dates require a 20% deposit.':'')
const serviceSummary=s=>[optionName(s),priceText(s),serviceNote(s)].filter(Boolean).join(' · ')

const deposits='Coffee and cocktail consultations are prepaid in full. Other local Edmonton dates require a 20% deposit. A hotel incall may require an additional deposit of $89–120 by day or $180–250 at night. I may waive it for established clients.'
const flights='Domestic fly-in dates require a 50% deposit. International trips are prepaid and include an additional $1,500 for travel and expenses. International visits and travelling together are for established clients.'
const driving='I travel up to four hours from Edmonton for dates of at least three hours. Please arrange a location. A one-to-two-hour drive is listed at $100. Other drives are listed at $200. Ask which rate applies to your itinerary.'
const cancellations='If I cancel, I return the full deposit. If you cancel at least three days ahead, half the deposit can be refunded or the deposit applied to a new date. With 24–48 hours’ notice, I may carry the deposit forward. Please ask about other time windows and how cancellations apply to prepaid dates before making plans.'
const vipTerms='Monthly and quarterly VIP plans include priority scheduling. They are prepaid, non-refundable and do not renew automatically. You cannot apply them to existing dates. Use VIP time within 30 days. Ask how that period applies to a quarterly plan before choosing one. I may offer a seven-day extension in an emergency.'
function serviceTerms(s){
 switch(s.group){
  case 'remote': return []
  case 'vip': return [vipTerms]
  case 'travel': return [driving,flights,cancellations]
  default: return [deposits,flights,cancellations]
 }
}
