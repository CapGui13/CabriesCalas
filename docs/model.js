const ADMIN_DEFAULT={"hero":"Le club organise des tournois les lundis, mardis et jeudis à {horaire}.","intro":"Un club de proximité, entre Aix-en-Provence et Marseille.","president":"Pascal Wolff","vice":"Véronique Fouchet","tresorier":"Gérard Lacombe","secretaire":"Sylvie Capron","lieu":"Le club vous accueille à L’Oustau per Touti, à environ 200 mètres du village de Calas. Venez partager un moment de réflexion, de jeu et de convivialité autour des tables de bridge.","histoire":"Le château de Trébillane remonte au XIIIe siècle. Ancienne seigneurie, puis exploitation agricole et bergerie jusqu’en 1982, il est racheté par la commune en 1985. Réhabilité, le lieu accueille des activités associatives depuis 1993.","inittexte":"Règles, premières enchères et jeu de la carte : des exercices pour acquérir les bons réflexes.","inithoraire":"Mardi à 10h","initnote":"Cours d’initiation assuré par Chantal Boyé.","perftexte":"Enchères, jeu du déclarant et défense : consolidez vos acquis.","perfhoraire":"Mercredi à 10h","perfnote":"Cours de perfectionnement assuré par Chantal Boyé.","cotisation":"25 €","licence":"40 €","carte":"40 €","cartetexte":"11 tournois. Réservée aux membres, payable uniquement par carte bancaire.","rate0_0":"Carte","rate0_1":"5,50 €","rate1_0":"Carte + 1 €","rate1_1":"6,50 €","rate2_0":"Carte + 2 €","rate2_1":"8,00 €","rate3_0":"À confirmer","rate3_1":"À confirmer","rate4_0":"Hors carte","rate4_1":"À confirmer","tarifnote":"Tarifs 2024–2025 de l’ancien site, à confirmer pour 2026–2027.","cartedetail":"La carte permet de régler son tournoi ou celui d’un membre ou invité, selon les modalités du club.","email":"bridgecabries@gmail.com","telephone":"04 42 69 09 76","contactnote":"Téléphone aux heures de jeu : lundi, mardi et jeudi à partir de {horaire}.","adresse":"L’Oustau per Touti · La Trébillane\n8493 avenue René Cassin\n13480 Cabriès","acces":"À deux pas du village de Calas, sur le site de La Trébillane.","start":"2026-11-01","end":"2027-04-30","regtime":"14:15","reg0":"Trophée du Voyage","reg1":"Octopus","reg2":"Ronde de France","reg3":"Roy René","reg4":"Ronde de France","events":[{"date":"2026-12-11","time":"16:30","name":"Tournoi du vendredi","cancel":false},{"date":"2027-02-05","time":"16:30","name":"Tournoi de la Chandeleur","cancel":false},{"date":"2027-03-05","time":"16:30","name":"Tournoi du vendredi","cancel":false},{"date":"2027-04-09","time":"16:30","name":"Tournoi du vendredi","cancel":false}],"news":"","cardtexte":"Des donnes commentées pour progresser à la carte, en attaque comme en défense.","cardhoraire":"Un lundi par mois à 9h45","cardnote":"Cours de jeu de la carte assuré par Guillaume Capron."};
const ADMIN_GROUPS={
  "Accueil": [
    {
      "key": "hero",
      "label": "Sous-titre violet de l’accueil ({horaire} = horaire des tournois)",
      "kind": "textarea"
    },
    {
      "key": "news",
      "label": "Annonce à la une (facultative, affichée dans la tuile Vie du club)",
      "kind": "textarea"
    }
  ],
  "Le club": [
    {
      "key": "president",
      "label": "Président",
      "kind": "text"
    },
    {
      "key": "vice",
      "label": "Vice-présidence",
      "kind": "text"
    },
    {
      "key": "tresorier",
      "label": "Trésorier",
      "kind": "text"
    },
    {
      "key": "secretaire",
      "label": "Secrétaire",
      "kind": "text"
    },
    {
      "key": "lieu",
      "label": "Présentation du lieu",
      "kind": "textarea"
    },
    {
      "key": "histoire",
      "label": "Historique",
      "kind": "textarea"
    }
  ],
  "Vie du club": [
    {
      "key": "inittexte",
      "label": "Description — initiation",
      "kind": "textarea"
    },
    {
      "key": "inithoraire",
      "label": "Créneau — initiation",
      "kind": "text"
    },
    {
      "key": "initnote",
      "label": "Intitulé — initiation",
      "kind": "text"
    },
    {
      "key": "perftexte",
      "label": "Description — perfectionnement",
      "kind": "textarea"
    },
    {
      "key": "perfhoraire",
      "label": "Créneau — perfectionnement",
      "kind": "text"
    },
    {
      "key": "perfnote",
      "label": "Intitulé — perfectionnement",
      "kind": "text"
    },
    {
      "key": "cardtexte",
      "label": "Description — jeu de la carte",
      "kind": "textarea"
    },
    {
      "key": "cardhoraire",
      "label": "Créneau — jeu de la carte",
      "kind": "text"
    },
    {
      "key": "cardnote",
      "label": "Intitulé — jeu de la carte",
      "kind": "text"
    }
  ],
  "Calendrier": [
    {
      "key": "start",
      "label": "Début du programme",
      "kind": "date"
    },
    {
      "key": "end",
      "label": "Fin du programme",
      "kind": "date"
    },
    {
      "key": "regtime",
      "label": "Horaire commun des tournois réguliers",
      "kind": "time"
    },
    {
      "key": "reg0",
      "label": "1er lundi",
      "kind": "text"
    },
    {
      "key": "reg1",
      "label": "Autres lundis",
      "kind": "text"
    },
    {
      "key": "reg2",
      "label": "Mardi",
      "kind": "text"
    },
    {
      "key": "reg3",
      "label": "1er jeudi",
      "kind": "text"
    },
    {
      "key": "reg4",
      "label": "Autres jeudis",
      "kind": "text"
    }
  ],
  "Tarifs": [
    {
      "key": "cotisation",
      "label": "Cotisation club",
      "kind": "text"
    },
    {
      "key": "licence",
      "label": "Licence FFB",
      "kind": "text"
    },
    {
      "key": "carte",
      "label": "Prix de la carte",
      "kind": "text"
    },
    {
      "key": "cartetexte",
      "label": "Conditions de la carte",
      "kind": "textarea"
    },
    {
      "key": "rate0_0",
      "label": "Ronde de France — avec carte",
      "kind": "text"
    },
    {
      "key": "rate0_1",
      "label": "Ronde de France — sans carte / non-membre",
      "kind": "text"
    },
    {
      "key": "rate1_0",
      "label": "Roy René — avec carte",
      "kind": "text"
    },
    {
      "key": "rate1_1",
      "label": "Roy René — sans carte / non-membre",
      "kind": "text"
    },
    {
      "key": "rate2_0",
      "label": "Trophée du Voyage — avec carte",
      "kind": "text"
    },
    {
      "key": "rate2_1",
      "label": "Trophée du Voyage — sans carte / non-membre",
      "kind": "text"
    },
    {
      "key": "rate3_0",
      "label": "Octopus — avec carte",
      "kind": "text"
    },
    {
      "key": "rate3_1",
      "label": "Octopus — sans carte / non-membre",
      "kind": "text"
    },
    {
      "key": "rate4_0",
      "label": "Vendredi — avec carte",
      "kind": "text"
    },
    {
      "key": "rate4_1",
      "label": "Vendredi — sans carte / non-membre",
      "kind": "text"
    },
    {
      "key": "tarifnote",
      "label": "Saison / précision",
      "kind": "text"
    },
    {
      "key": "cartedetail",
      "label": "Fonctionnement",
      "kind": "textarea"
    }
  ]
};
Object.assign(ADMIN_DEFAULT,{newsStart:'',newsEnd:'',closures:[]});
ADMIN_GROUPS.Accueil.push({key:'newsStart',label:'Début de l’annonce (facultatif)',kind:'date'},{key:'newsEnd',label:'Fin de l’annonce (incluse, facultative)',kind:'date'});
ADMIN_GROUPS.Accueil.push(...[
  {
    "key": "email",
    "label": "Adresse e-mail",
    "kind": "email"
  },
  {
    "key": "telephone",
    "label": "Téléphone",
    "kind": "tel"
  },
  {
    "key": "contactnote",
    "label": "Disponibilité téléphonique ({horaire} = horaire des tournois)",
    "kind": "textarea"
  },
  {
    "key": "adresse",
    "label": "Adresse (une ligne par élément)",
    "kind": "textarea"
  },
  {
    "key": "acces",
    "label": "Précisions accès",
    "kind": "textarea"
  }
]);
function closureFor(d,date){return d.closures.find(c=>c.start<=date&&date<=c.end)||null;}
function activeNews(d,date){return d.news&&(!d.newsStart||date>=d.newsStart)&&(!d.newsEnd||date<=d.newsEnd)?d.news:'';}
const copyData=x=>JSON.parse(JSON.stringify(x));const formatTime=t=>t.replace(':','h');const toMinutes=t=>Number(t.slice(0,2))*60+Number(t.slice(3));const validDate=s=>typeof s==='string'&&/^\d{4}-\d{2}-\d{2}$/.test(s)&&Number.isFinite(Date.parse(s+'T12:00:00Z'))&&new Date(s+'T12:00:00Z').toISOString().slice(0,10)===s;const validTime=s=>typeof s==='string'&&/^([01]\d|2[0-3]):[0-5]\d$/.test(s);
function validateData(d){if(!d||typeof d!=='object'||Array.isArray(d))throw Error('Données invalides.');d={newsStart:'',newsEnd:'',closures:[],cardtexte:ADMIN_DEFAULT.cardtexte,cardhoraire:ADMIN_DEFAULT.cardhoraire,cardnote:ADMIN_DEFAULT.cardnote,...d};if(d.perftexte==='Enchères, jeu du déclarant et défense : progressez grâce aux donnes commentées.')d.perftexte=ADMIN_DEFAULT.perftexte;if(d.cardtexte==='Des cours consacrés au jeu de la carte.')d.cardtexte=ADMIN_DEFAULT.cardtexte;const oldCourseNotes={"initnote":"Cours assuré par Chantal Boyé.","perfnote":"Cours assuré par Chantal Boyé.","cardnote":"Cours assuré par Guillaume Capron."};for(const [k,v] of Object.entries(oldCourseNotes))if(d[k]===v)d[k]=ADMIN_DEFAULT[k];for(const [k,v] of Object.entries(ADMIN_DEFAULT)){if(k==='events'||k==='closures')continue;if(typeof d[k]!=='string'||d[k].length>1500)throw Error('Champ invalide : '+k);if(!['news','newsStart','newsEnd'].includes(k)&&!d[k].trim())throw Error('Un champ obligatoire est vide : '+k);}if(!validDate(d.start)||!validDate(d.end)||d.start>d.end||(Date.parse(d.end)-Date.parse(d.start))/86400000>730)throw Error('Période invalide (maximum deux ans).');if(!validTime(d.regtime))throw Error('Horaire régulier invalide.');if(!/^[A-Za-z0-9.!#$%&'*+/=^_`{|}~-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$/.test(d.email)||/[?&#%]/.test(d.email))throw Error('Adresse e-mail invalide.');if(!/^[+\d\s().-]{6,30}$/.test(d.telephone))throw Error('Téléphone invalide.');if(!Array.isArray(d.events)||d.events.length>200)throw Error('Liste des événements invalide.');const seen=new Set();for(const e of d.events){if(!e||!validDate(e.date)||e.date<d.start||e.date>d.end||seen.has(e.date)||typeof e.cancel!=='boolean'||(!validTime(e.time)||typeof e.name!=='string'||!e.name.trim()||e.name.length>120))throw Error('Événement invalide, hors période ou date en double.');seen.add(e.date);}if((d.newsStart&&!validDate(d.newsStart))||(d.newsEnd&&!validDate(d.newsEnd))||(d.newsStart&&d.newsEnd&&d.newsStart>d.newsEnd))throw Error('Période de publication invalide.');if(!Array.isArray(d.closures)||d.closures.length>100)throw Error('Liste des fermetures invalide.');const closures=d.closures.map(c=>{if(!c||!validDate(c.start)||!validDate(c.end)||c.start>c.end||c.start<d.start||c.end>d.end||typeof c.reason!=='string'||!c.reason.trim()||c.reason.length>120)throw Error('Fermeture invalide ou hors programme.');return {start:c.start,end:c.end,reason:c.reason};}).sort((a,b)=>a.start.localeCompare(b.start));for(let i=1;i<closures.length;i++)if(closures[i].start<=closures[i-1].end)throw Error('Les fermetures ne doivent pas se chevaucher.');return Object.fromEntries(Object.keys(ADMIN_DEFAULT).map(k=>[k,k==='closures'?closures:k==='events'?d.events.map(({date,time,name,cancel})=>({date,time,name,cancel})):d[k]]));}

if(typeof module!=="undefined"&&module.exports)module.exports={ADMIN_DEFAULT,ADMIN_GROUPS,validateData,copyData,closureFor,activeNews};
