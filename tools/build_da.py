"""Build da/index.html from index.html.

The Danish page shares the English page's markup, styles (assets/site.css) and
script (assets/site.js); only the words differ. Edit index.html, then run
`python3 tools/build_da.py`. Every English snippet below must appear in
index.html exactly as many times as stated, or the build stops and tells you
which text changed, so the two languages can't drift apart silently.
"""
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
src = (ROOT / "index.html").read_text(encoding="utf-8")

FAQ = [
    ("Vi er ikke en AI-virksomhed. Er det her for os?",
     "Ja, det er netop dem, det er til. I behøver ikke data scientists eller nyt software. Hvis jeres team gentager de samme ordrer, mails, dokumenter eller procesopgaver hver uge, kan vi som regel sige i ét opkald på 30 minutter, om det kan betale sig at automatisere."),
    ("Bygger I kun, eller rådgiver I også?",
     "Begge dele. Nogle kunder starter med rådgivning: et Process X-ray eller en gennemgang af en arbejdsgang, der viser, hvor AI passer ind, og hvad det er værd. Andre ved allerede, hvilken arbejdsgang de vil have automatiseret. Uanset hvad bliver vi med gennem udviklingen og driver det, vi leverer, så vores råd bliver testet mod virkeligheden."),
    ("Hvad sker der i det første opkald?",
     "I viser os én arbejdsgang, der tager tid fra jeres team. Vi stiller nogle spørgsmål om mængder, systemer og data og siger ærligt, om AI kan hjælpe, hvordan et pilotprojekt ville se ud, og hvad det ville kræve. Ingen slides og ingen forpligtelser."),
    ("Hvad koster et pilotprojekt?",
     "Et pilotprojekt har en fast pris, der aftales på forhånd, og omfatter én arbejdsgang over fire uger. Halvdelen betales ved start, og resten kun, hvis vi når de mål, vi har aftalt med jer. Inden da viser vi jer vores resultat på tre af jeres egne tidligere sager, uden beregning, så I ved, hvad I køber. Vi giver jer prisen efter det første opkald, når vi kender problemets størrelse."),
    ("Hvad sker der med vores data?",
     "Vi underskriver en databehandleraftale, før vi rører noget, holder behandlingen inden for EU, hvor det er muligt, sletter arbejdskopier, når projektet slutter, og bruger aldrig jeres data til at træne modeller for andre kunder."),
    ("Kan vi ikke bare bruge ChatGPT eller Copilot?",
     "Jo, ofte, når det gælder én persons enkeltopgaver, og Copilot og ChatGPT kan i dag også læse en indbakke og skrive et svarudkast. Det, de ikke gør, er at køre jeres proces: tjekke hver ordre mod jeres prislister og lager, lægge den ind i jeres ERP og blive målt på jeres egne tidligere sager, før nogen stoler på dem. Vi bygger systemet omkring modellen: koblet på jeres værktøjer, testet på jeres data, dækket af en databehandleraftale og vedligeholdt af os. Hvis en chatassistent er alt, I har brug for, siger vi det i første opkald."),
    ("Skal vi omorganisere virksomheden for at bruge AI?",
     "Nej. Store virksomheder kører AI-transformationer over flere år; det behøver I ikke. Vi tilrettelægger én arbejdsgang ad gangen: Vi ser på, hvordan arbejdet reelt foregår, aftaler med jeres team, hvilke trin en AI-agent tager, og hvor et menneske beslutter, og måler resultatet, før vi går videre. Nogle gange er den største gevinst et trin, som ingen har brug for længere."),
    ("Hvad er et Process X-ray helt præcist?",
     "En analyse på to uger til fast pris af den aktivitetslog, et af jeres forretningssystemer allerede gemmer. Vi kalder det et X-ray, fordi det viser, hvad der sker inde i en proces, uden at ændre noget. I får et kort over, hvordan sagerne reelt flyder, hvor tiden går tabt, hvem der er overbelastet, og hvilke forbedringer der bedst kan betale sig først. Vi skal kun bruge ét udtræk med fire kolonner: sags-ID, trin, tidsstempel og person eller team. Vi har aldrig brug for adgang til jeres systemer."),
    ("Hvem ejer det, I bygger?",
     "Det gør I. Jeres data, jeres resultater og alt, hvad vi sætter op til jer (regler, instruktioner og konfiguration), tilhører jer. Vores generelle værktøjskasse til at læse dokumenter og måle nøjagtighed forbliver vores, og I kan bruge den, så længe I bruger løsningen. Der er ingen binding."),
    ("I er en ung virksomhed. Hvorfor skal vi stole på jer?",
     "Godt spørgsmål. Vi er tidligt i gang, og derfor beviser vi det på jeres egne dokumenter, før I betaler noget, og derfor afhænger halvdelen af pilotprisen af, at vi når de mål, vi aftaler. I arbejder direkte med de to ingeniører, der bygger jeres system, alt er dækket af en skriftlig aftale, og I kan tjekke vores registrering på virk.dk."),
]

TITLE = "GoldenDane · Driftsrådgivning og AI-agenter"
DESC = ("Københavnske ingeniører inden for anvendt AI. Vi hjælper jer med at tilrettelægge driften på ny og bygger og driver "
        "derefter AI-agenter, der arbejder side om side med jeres medarbejdere, bevist på jeres egne data først.")
OG_DESC = ("Specifikationer, udbud, ordrer og kundemails: Vi tilrettelægger arbejdet på ny og bygger og driver derefter AI-agenter, "
           "der tager første gennemgang, mens jeres medarbejdere godkender hvert resultat. Bevist på jeres egne data først.")

org = {"@context": "https://schema.org", "@type": "ProfessionalService", "name": "GoldenDane", "legalName": "GoldenDane ApS",
       "url": "https://goldenda.com/da/", "logo": "https://goldenda.com/assets/brand/goldendane-mark.png",
       "image": "https://goldenda.com/og-image.png", "email": "hello@goldenda.com", "telephone": "+45 50 39 84 24",
       "taxID": "46351789", "inLanguage": "da",
       "address": {"@type": "PostalAddress", "streetAddress": "Stengårds Allé 78", "postalCode": "2800", "addressLocality": "Kongens Lyngby", "addressCountry": "DK"}, "areaServed": ["Denmark", "Sweden", "United Kingdom"],
       "founder": [{"@type": "Person", "name": "Soheil Ghoreishi", "jobTitle": "Medstifter og CEO"},
                   {"@type": "Person", "name": "Vadim Ionas", "jobTitle": "Medstifter og CTO"}],
       "description": "Driftsrådgivning og anvendt AI: Vi tilrettelægger én arbejdsgang ad gangen og bygger og driver derefter AI-agenter, der arbejder sammen med mennesker, inden for specifikation til tilbud, udbud og bud, ordremodtagelse, kundemails, produkt- og kundedata, dokumentation og Process X-rays."}
faq = {"@context": "https://schema.org", "@type": "FAQPage",
       "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ]}

HEAD = f"""<html lang="da">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{TITLE}</title>
<meta name="description" content="{DESC}">
<link rel="canonical" href="https://goldenda.com/da/">
<link rel="alternate" hreflang="en" href="https://goldenda.com/">
<link rel="alternate" hreflang="da" href="https://goldenda.com/da/">
<link rel="alternate" hreflang="x-default" href="https://goldenda.com/">
<meta property="og:title" content="{TITLE}">
<meta property="og:description" content="{OG_DESC}">
<meta property="og:type" content="website">
<meta property="og:url" content="https://goldenda.com/da/">
<meta property="og:site_name" content="GoldenDane">
<meta property="og:locale" content="da_DK">
<meta property="og:locale:alternate" content="en_GB">
<meta property="og:image" content="https://goldenda.com/og-image-da.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#10181A">
<meta name="color-scheme" content="only light">
<link rel="icon" type="image/svg+xml" href="../assets/favicon.svg">
<link rel="icon" type="image/png" sizes="32x32" href="../assets/favicon-32.png">
<link rel="apple-touch-icon" href="../assets/apple-touch-icon.png">
<link rel="preload" href="../assets/fonts/fraunces-latin-opsz-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="../assets/fonts/ibm-plex-sans-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="../assets/fonts.css">
<script type="application/ld+json">
{json.dumps(org, ensure_ascii=False)}
</script>
<script type="application/ld+json">
{json.dumps(faq, ensure_ascii=False)}
</script>
<link rel="stylesheet" href="../assets/site.css?v=20261202b">
</head>"""

head_start = src.index('<html lang="en">')
head_end = src.index("</head>") + len("</head>")
out = src[:head_start] + HEAD + src[head_end:]

# (English, Danish, expected count)
R = [
    # navigation and chrome
    ('<a class="skip" href="#main">Skip to content</a>', '<a class="skip" href="#main">Spring til indhold</a>', 1),
    ('aria-label="GoldenDane, back to top"', 'aria-label="GoldenDane, til toppen"', 1),
    ('aria-label="Main"', 'aria-label="Hovedmenu"', 1),
    ('<a class="lang" href="da/" hreflang="da" lang="da" aria-label="Dansk version"><svg class="flag" viewBox="0 0 37 28" aria-hidden="true"><rect width="37" height="28" fill="#C8102E"/><path d="M12 0h4v28h-4zM0 12h37v4H0z" fill="#fff"/></svg><span class="lang-l">Dansk</span><span class="lang-s">DA</span></a>',
     '<a class="lang" href="../" hreflang="en" lang="en" aria-label="English version"><svg class="flag" viewBox="0 0 60 30" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><clipPath id="uk-a"><path d="M0 0v30h60V0z"/></clipPath><clipPath id="uk-b"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><g clip-path="url(#uk-a)"><path d="M0 0v30h60V0z" fill="#012169"/><path d="M0 0l60 30m0-30L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30m0-30L0 30" clip-path="url(#uk-b)" stroke="#C8102E" stroke-width="4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#C8102E" stroke-width="6"/></g></svg><span class="lang-l">English</span><span class="lang-s">EN</span></a>', 1),
    ('<span class="long">Book a call</span><span class="short">Contact</span>', '<span class="long">Book et opkald</span><span class="short">Kontakt</span>', 1),
    ('aria-label="Open menu"', 'aria-label="Åbn menu"', 1),

    # hero
    ('We automate the admin your team still does <em>by hand.</em>', 'Vi automatiserer det papirarbejde, jeres team stadig laver <em>i hånden.</em>', 1),
    ('Book a 30-minute call <span class="arr"', 'Book et opkald på 30 min. <span class="arr"', 1),
    ('<a class="btn btn-ghost" href="process-xray.html">See a sample report</a>', '<a class="btn btn-ghost" href="../process-xray.html" hreflang="en">Se en eksempelrapport</a>', 1),

    # hero mock
    ('aria-label="Examples of what GoldenDane systems do"', 'aria-label="Eksempler på, hvad GoldenDanes systemer gør"', 1),
    ('aria-label="Example workflows"', 'aria-label="Eksempler på arbejdsgange"', 1),
    ('>Order intake<span', '>Ordremodtagelse<span', 1),
    ('>Customer email<span', '>Kundemail<span', 1),
    ('>Tender review<span', '>Udbudsgennemgang<span', 1),
    ('Order inbox → ERP', 'Ordreindbakke → ERP', 1),
    ('Email from Purchasing, customer #2041', 'Mail fra Indkøb, kunde #2041', 1),
    ('PDF order · read in 9 s', 'PDF-ordre · læst på 9 s', 1),
    ('Oak board 22×145, 3.0 m<span class="sku">SKU 10-2215 · price list B</span></span><span class="q">240 pcs</span>',
     'Egebræt 22×145, 3,0 m<span class="sku">SKU 10-2215 · prisliste B</span></span><span class="q">240 stk.</span>', 1),
    ('Deck screws A4 5×60<span class="sku">SKU 33-0560 · box of 200</span></span><span class="q">12 box</span>',
     'Terrasseskruer A4 5×60<span class="sku">SKU 33-0560 · æske à 200</span></span><span class="q">12 æsker</span>', 1),
    ('Galvanised post anchor<span class="sku">SKU 41-0090 · stock 64</span></span><span class="q">80 pcs</span>',
     'Galvaniseret stolpesko<span class="sku">SKU 41-0090 · lager 64</span></span><span class="q">80 stk.</span>', 1),
    ('80 anchors ordered, 64 in stock. Split the delivery or offer the 41-0095 alternative?',
     '80 stolpesko bestilt, 64 på lager. Del leverancen op eller tilbyd alternativet 41-0095?', 1),
    ('↳ Stock: warehouse 1 · Customer terms: partial delivery allowed', '↳ Lager: lager 1 · Kundevilkår: dellevering tilladt', 1),
    ('<b>3</b> lines · <b>1</b> needs a human · delivery Thu 15 Oct', '<b>3</b> linjer · <b>1</b> kræver en person · levering tor. 15. okt.', 1),
    ('<button class="approve" type="button" data-done="Posted ✓" data-note="<b>2</b> lines posted to the ERP · <b>1</b> waiting for your decision · logged">Post to ERP</button>', '<button class="approve" type="button" data-done="Sendt ✓" data-note="<b>2</b> linjer lagt i ERP · <b>1</b> venter på din beslutning · logget">Send til ERP</button>', 1),
    ('Customer service · shared inbox', 'Kundeservice · fælles indbakke', 1),
    ('New email · order #10482', 'Ny mail · ordre #10482', 1),
    ('Topic: delivery + returns', 'Emne: levering + returnering', 1),
    ('“Hi, my order hasn\'t arrived yet. If it comes after the weekend, can I still return it?”',
     '“Hej, min ordre er ikke kommet endnu. Hvis den kommer efter weekenden, kan jeg så stadig returnere den?”', 1),
    ('<span class="req-id">Draft reply</span><span class="tag ok">Sources found</span>', '<span class="req-id">Svarudkast</span><span class="tag ok">Kilder fundet</span>', 1),
    ('Hi Anna, your order left our warehouse on 6 October and is out for delivery today. And yes: you can return it within 30 days of delivery, free of charge.',
     'Hej Anna. Din ordre forlod vores lager den 6. oktober og er ude til levering i dag. Og ja: du kan returnere den gratis inden for 30 dage efter levering.', 1),
    ('↳ Order system #10482 · Returns policy §2', '↳ Ordresystem #10482 · Returpolitik §2', 1),
    ('<span class="req-id">Same queue</span><span class="tag ok">11 drafted</span>', '<span class="req-id">Samme kø</span><span class="tag ok">11 udkast</span>', 1),
    ('11 more delivery-status emails drafted and waiting for a quick review.', '11 mails mere om leveringsstatus har fået et svarudkast og venter på et hurtigt kig.', 1),
    ('Drafted in <b>4 s</b> · in your house style', 'Udkast på <b>4 s</b> · i jeres egen tone', 1),
    ('<button class="approve" type="button" data-done="Sent ✓" data-note="Reply sent to Anna · logged with its sources">Approve &amp; send</button>', '<button class="approve" type="button" data-done="Sendt ✓" data-note="Svar sendt til Anna · logget med kilder">Godkend og send</button>', 1),
    ('Tender review · harbour bridge', 'Udbudsgennemgang · havnebro', 1),
    ('Tender package (7 files)', 'Udbudsmateriale (7 filer)', 1),
    ('412 pages · read in 6 min', '412 sider · læst på 6 min', 1),
    ('REQ-014 · Structural', 'REQ-014 · Konstruktion', 1),
    ('Fatigue design for steel components per EN 1993-1-9, detail category ≥ 71.', 'Udmattelsesdimensionering af stålkomponenter efter EN 1993-1-9, kærvklasse ≥ 71.', 1),
    ('↳ Specification B, p. 87 §4.3.2', '↳ Specifikation B, s. 87 §4.3.2', 1),
    ('REQ-022 · Documentation', 'REQ-022 · Dokumentation', 1),
    ('As-built BIM model due within 30 days. Conflicts with Appendix 2 (60 days).', 'Som udført-BIM-model skal afleveres inden for 30 dage. Modstrider Bilag 2 (60 dage).', 1),
    ('↳ Contract, p. 12 · Appendix 2, p. 3', '↳ Kontrakt, s. 12 · Bilag 2, s. 3', 1),
    ('<b>143</b> requirements · <b>2</b> need a human', '<b>143</b> krav · <b>2</b> kræver en person', 1),
    ('<button class="approve" type="button" data-done="Approved ✓" data-note="List approved and exported · logged">Review &amp; approve</button>', '<button class="approve" type="button" data-done="Godkendt ✓" data-note="Listen er godkendt og eksporteret · logget">Gennemgå og godkend</button>', 1),
    ('Illustrations of our systems · not client data', 'Illustrationer af vores systemer · ikke kundedata', 1),

    # trust bar
    ('aria-label="Why you can trust us"', 'aria-label="Hvorfor I kan stole på os"', 1),
    ('<h3>Registered Danish company</h3>', '<h3>Registreret dansk virksomhed</h3>', 1),
    ('Verify on virk.dk&nbsp;↗', 'Tjek os på virk.dk&nbsp;↗', 1),
    ('<h3>GDPR before anything else</h3>\n      <p>Data processing agreement signed before we see any data. EU processing where possible.</p>',
     '<h3>GDPR før alt andet</h3>\n      <p>Databehandleraftale underskrevet, før vi ser data. Behandling i EU, hvor det er muligt.</p>', 1),
    ('<h3>Fixed price, no lock-in</h3>\n      <p>Pilots are priced up front, and half is paid only if the agreed targets are met. What we build for you is yours.</p>',
     '<h3>Fast pris, ingen binding</h3>\n      <p>Pilotprojekter prissættes på forhånd, og halvdelen betales kun, hvis de aftalte mål nås. Det, vi bygger til jer, er jeres.</p>', 1),
    ('<h3>Measured, not promised</h3>\n      <p>We report accuracy on your own data before go-live, and keep measuring after.</p>',
     '<h3>Målt, ikke lovet</h3>\n      <p>Vi rapporterer nøjagtigheden på jeres egne data, før løsningen går i drift, og bliver ved med at måle bagefter.</p>', 1),

    # services

    # proof
    ('<div class="eyebrow">Our own test · public documents</div>\n      <h2>We ran our tender agent on a real 62-page tender.</h2>',
     '<div class="eyebrow">Vores egen test · offentlige dokumenter</div>\n      <h2>Vi kørte vores udbudsagent på et rigtigt udbud på 62 sider.</h2>', 1),
    ("Before we ask for your documents, we test on public ones. We gave our agent a published 2019 lighting tender from Elzach, Germany. It read the tender, matched each position to manufacturers' public data sheets and drafted the bid entries.",
     'Før vi beder om jeres dokumenter, tester vi på offentlige. Vi gav vores agent et offentliggjort belysningsudbud fra 2019 fra Elzach i Tyskland. Den læste udbuddet, matchede hver position med producenternes offentlige datablade og skrev udkast til tilbudsposterne.', 1),
    ('<dd>pages read, in German</dd>', '<dd>sider læst, på tysk</dd>', 1),
    ('<dd>light-fitting positions found, <b>240 units</b> in total</dd>', '<dd>armaturpositioner fundet, <b>240 armaturer</b> i alt</dd>', 1),
    ('<dd>contingency items found alongside them</dd>', '<dd>optionsposter fundet ved siden af</dd>', 1),
    ('<h3>See it on your own documents</h3>\n        <p>Send us three past tenders, specifications or RFQs, with the answers you sent. Under an NDA and a data processing agreement, we show you side by side what our agent would have drafted, before you commit to anything.</p>',
     '<h3>Se det på jeres egne dokumenter</h3>\n        <p>Send os tre tidligere udbud, specifikationer eller forespørgsler sammen med de svar, I sendte. Under en fortrolighedsaftale og en databehandleraftale viser vi jer side om side, hvad vores agent ville have skrevet, før I forpligter jer til noget.</p>', 1),
    ('Request a proof <span class="arr"', 'Bed om en test <span class="arr"', 1),
    ('Our own test on public data, not a client project. In live use, your estimator checks and approves every line before anything is sent.',
     'Vores egen test på offentlige data, ikke et kundeprojekt. I drift tjekker og godkender jeres kalkulatør hver linje, før noget bliver sendt.', 1),
    ('<div class="eyebrow">Not sure where to start?</div>\n        <h3>Begin with a two-week Process X-ray.</h3>\n        <p>We analyse one export from your ERP, ticketing or case system and show you where work really waits, loops and piles up. No system access, fixed price.</p>\n        <p><a class="link" href="#xray">How the X-ray works →</a></p>',
     '<div class="eyebrow">I tvivl om, hvor I skal starte?</div>\n        <h3>Start med et Process X-ray på to uger.</h3>\n        <p>Vi analyserer ét udtræk fra jeres ERP-, ticket- eller sagssystem og viser, hvor arbejdet faktisk venter, går i ring og hober sig op. Ingen systemadgang, fast pris.</p>\n        <p><a class="link" href="#xray">Sådan virker et X-ray →</a></p>', 1),

    # who we help
    ('<div class="eyebrow">Who we help</div>\n      <h2>For companies whose experts spend their days in documents.</h2>\n      <p class="lede">You don\'t need to be technical, and you don\'t need new software. These are the teams we work with most.</p>',
     '<div class="eyebrow">Hvem vi hjælper</div>\n      <h2>Til virksomheder, hvis fagfolk bruger dagen på dokumenter.</h2>\n      <p class="lede">I behøver ikke være tekniske, og I behøver ikke nyt software. Det er de teams, vi oftest arbejder med.</p>', 1),
    ('<h3>Distributors and wholesalers</h3><p>Orders from email and PDF entered in the ERP. Products matched, exceptions sent to a person.</p>',
     '<h3>Grossister og distributører</h3><p>Ordrer fra mail og PDF lagt ind i ERP-systemet. Varer matchet, undtagelser sendt til en person.</p>', 1),
    ('<h3>Construction, installation and engineering</h3><p>Tenders turned into requirement lists and a pricing basis. Change orders tracked to their source.</p>',
     '<h3>Byggeri, installation og ingeniørarbejde</h3><p>Udbud omsat til kravlister og prisgrundlag. Ændringsordrer sporet tilbage til kilden.</p>', 1),
    ('<h3>Property owners and facility services</h3><p>Tenant requests sorted and answered in draft. Service contracts turned into a plan for each site.</p>',
     '<h3>Ejendomsejere og facility services</h3><p>Lejerhenvendelser sorteret og besvaret i udkast. Servicekontrakter omsat til en plan for hver lokation.</p>', 1),
    ('<h3>Groups built through acquisitions</h3><p>Many companies doing the same admin in different systems. One redesigned workflow they can all use.</p>',
     '<h3>Koncerner bygget gennem opkøb</h3><p>Mange virksomheder, der laver det samme papirarbejde i forskellige systemer. Én ny arbejdsgang, de alle kan bruge.</p>', 1),
    ('Don\'t see your team? <a class="link" href="#contact">Tell us which task eats your week</a> and we\'ll say honestly whether we can help.',
     'Kan I ikke se jeres team? <a class="link" href="#contact">Fortæl os, hvilken opgave der sluger jeres uge</a>, så siger vi ærligt, om vi kan hjælpe.', 1),

    # worked example
    ('<div class="eyebrow">A worked example</div>\n      <h2>Mette is a bid manager, not a copy-paste machine.</h2>\n      <p class="lede">Mette works at a 60-person engineering consultancy. A new tender lands every week, and each one runs to hundreds of pages. Here\'s her Monday before and after.</p>',
     '<div class="eyebrow">Et konkret eksempel</div>\n      <h2>Mette er tilbudsansvarlig, ikke en copy-paste-maskine.</h2>\n      <p class="lede">Mette arbejder i et rådgivende ingeniørfirma med 60 ansatte. Der lander et nyt udbud hver uge, og hvert udbud fylder hundredvis af sider. Her er hendes mandag før og efter.</p>', 1),
    ('<h3>Before</h3><span class="day-label">By hand</span>', '<h3>Før</h3><span class="day-label">I hånden</span>', 1),
    ('Downloads seven files, 412 pages in total. Opens a blank spreadsheet.', 'Downloader syv filer, 412 sider i alt. Åbner et tomt regneark.', 1),
    ('A senior engineer joins to read the technical specification line by line.', 'En senioringeniør hjælper med at læse den tekniske specifikation linje for linje.', 1),
    ('Finds a deadline in an appendix that contradicts the contract. Starts that section again.', 'Finder en frist i et bilag, der modsiger kontrakten. Starter forfra på det afsnit.', 1),
    ('The requirements list is "mostly done". Nobody is sure what was missed.', 'Kravlisten er “næsten færdig”. Ingen ved med sikkerhed, hvad der er overset.', 1),
    ('<span>Time spent by two people</span><strong>~14 hours</strong>', '<span>Tid brugt af to personer</span><strong>~14 timer</strong>', 1),
    ('<h3>With GoldenDane</h3><span class="day-label">AI drafts, people decide</span>', '<h3>Med GoldenDane</h3><span class="day-label">AI laver udkastet, mennesker beslutter</span>', 1),
    ('Drops the tender package into the review tool.', 'Lægger udbudsmaterialet i gennemgangsværktøjet.', 1),
    ('Gets 143 requirements, each linked to the exact page and paragraph.', 'Får 143 krav, hver med henvisning til den præcise side og det præcise afsnit.', 1),
    ('Two conflicts are flagged for a human, including the appendix deadline.', 'To konflikter markeres til en person, herunder fristen i bilaget.', 1),
    ('The engineer reviews only the flagged items. The list is approved and exported.', 'Ingeniøren gennemgår kun de markerede punkter. Listen godkendes og eksporteres.', 1),
    ('<span>Time spent by two people</span><strong>~2 hours</strong>', '<span>Tid brugt af to personer</span><strong>~2 timer</strong>', 1),
    ('Mette is an illustrative example of the workflows we build for, not a client. Savings depend on your documents and team, which is exactly why we measure them in a short pilot before you commit to anything.',
     'Mette er et illustrativt eksempel på de arbejdsgange, vi bygger til, ikke en kunde. Besparelsen afhænger af jeres dokumenter og team, og netop derfor måler vi den i et kort pilotprojekt, før I forpligter jer til noget.', 1),

    # process x-ray
    ('<div class="eyebrow">Process X-ray · tested on real data</div>\n      <h2>Your systems already know where the time goes. We show you.</h2>\n      <p class="lede">A Process X-ray is a two-week analysis of the activity log your business systems already keep. Like an X-ray, it shows what\'s inside without opening anything up: no new software and no access to your systems, just one data export.</p>',
     '<div class="eyebrow">Process X-ray · testet på rigtige data</div>\n      <h2>Jeres systemer ved allerede, hvor tiden går. Vi viser jer det.</h2>\n      <p class="lede">Et Process X-ray er en analyse på to uger af den aktivitetslog, jeres forretningssystemer allerede gemmer. Ligesom et røntgenbillede viser det, hvad der foregår indeni, uden at åbne noget: intet nyt software og ingen adgang til jeres systemer, kun ét dataudtræk.</p>', 1),
    ('<dt>You send</dt><dd>One export from your ERP, ticketing, order or claims system, with four columns: <code>case ID</code> <code>step</code> <code>timestamp</code> <code>person or team</code></dd>',
     '<dt>I sender</dt><dd>Ét udtræk fra jeres ERP-, ticket-, ordre- eller skadesystem med fire kolonner: <code>sags-ID</code> <code>trin</code> <code>tidsstempel</code> <code>person eller team</code></dd>', 1),
    ('<dt>We take</dt><dd>Two weeks, at a fixed price agreed up front. We sign a data processing agreement before you send anything.</dd>',
     '<dt>Vi bruger</dt><dd>To uger til en fast pris, aftalt på forhånd. Vi underskriver en databehandleraftale, før I sender noget.</dd>', 1),
    ('<dt>You get</dt><dd>Your real process map, where the time goes, the bottlenecks and the fixes worth making first, with estimated impact, plus a walkthrough with your team.</dd>',
     '<dt>I får</dt><dd>Jeres faktiske proceskort: hvor tiden går, flaskehalsene og de forbedringer, der bedst kan betale sig først, med estimeret effekt, plus en gennemgang med jeres team.</dd>', 1),
    ('Here\'s what an X-ray found in 4,580 real support tickets from a public dataset:', 'Her er, hvad et X-ray fandt i 4.580 rigtige supportsager fra et offentligt datasæt:', 1),
    ('<b>Where 40 days of ticket time actually went</b><span>4,580 tickets · 2010–2014</span>', '<b>Hvor 40 dages sagstid reelt gik hen</b><span>4.580 sager · 2010–2014</span>', 1),
    ('aria-label="Share of all elapsed ticket time"', 'aria-label="Andel af den samlede sagstid"', 1),
    ('<span>Waiting window after the fix</span>', '<span>Ventevindue efter løsningen</span>', 1),
    ('<span>Hands-on handling</span>', '<span>Aktiv behandling</span>', 1),
    ('<span>Queue before pickup</span>', '<span>Kø, før sagen tages</span>', 1),
    ('<span>Parked in "Wait" status</span>', '<span>Parkeret i status “Wait”</span>', 1),
    ('<span>Escalated to development</span>', '<span>Eskaleret til udvikling</span>', 1),
    ('<span class="pct">72%</span>', '<span class="pct">72 %</span>', 1),
    ('<span class="pct">11%</span>', '<span class="pct">11 %</span>', 1),
    ('<span class="pct">9%</span>', '<span class="pct">9 %</span>', 1),
    ('<span class="pct">8%</span>', '<span class="pct">8 %</span>', 1),
    ('<span class="pct">1%</span>', '<span class="pct">1 %</span>', 1),
    ('Tickets took 40 days to close but only 6 to fix. Most of the difference was a fixed confirmation window, not work. Public data from an Italian software company\'s IT help desk; findings are associations, not proof of cause.',
     'Sagerne tog 40 dage at lukke, men kun 6 at løse. Det meste af forskellen var et fast bekræftelsesvindue, ikke arbejde. Offentlige data fra et italiensk softwarefirmas IT-helpdesk; resultaterne viser sammenhænge, ikke årsager.', 1),
    ('<span class="big">18.0</span><h3>days to fix if nobody picks it up within 3 days</h3><p>Tickets picked up within a day were fixed in 1.2 days. The queue, not the work, made the difference.</p>',
     '<span class="big">18,0</span><h3>dage til løsning, hvis ingen tager sagen inden for 3 dage</h3><p>Sager, der blev taget inden for en dag, blev løst på 1,2 dage. Det var køen, ikke arbejdet, der gjorde forskellen.</p>', 1),
    ('<span class="big">18.4</span><h3>days to fix after two or more handovers</h3><p>Tickets solved by the first person took 1 day. Every hand-off multiplied the time.</p>',
     '<span class="big">18,4</span><h3>dage til løsning efter to eller flere overdragelser</h3><p>Sager, der blev løst af den første person, tog 1 dag. Hver overdragelse gangede tiden op.</p>', 1),
    ('<span class="big">49%</span><h3>of all handovers went through one person</h3><p>A bottleneck in busy weeks, and a risk whenever they\'re away.</p>',
     '<span class="big">49 %</span><h3>af alle overdragelser gik gennem én person</h3><p>En flaskehals i travle uger og en risiko, når personen er væk.</p>', 1),
    ('<a class="btn btn-primary" href="process-xray.html">Read the full sample report <span class="arr" aria-hidden="true">→</span></a>',
     '<a class="btn btn-primary" href="../process-xray.html" hreflang="en">Læs hele eksempelrapporten (på engelsk) <span class="arr" aria-hidden="true">→</span></a>', 1),
    ('data-topic="Process X-ray">Ask about an X-ray of your process</a>', 'data-topic="Process X-ray">Spørg om et X-ray af jeres proces</a>', 1),

    # how we work
    ('<div class="eyebrow">How we work</div>\n      <h2>Prove it small. Then build it properly.</h2>\n      <p class="lede">You never pay for a big project on faith. Every engagement starts with one workflow and a number we can measure, and each step earns the next.</p>',
     '<div class="eyebrow">Sådan arbejder vi</div>\n      <h2>Bevis det i det små. Byg det så ordentligt.</h2>\n      <p class="lede">I betaler aldrig for et stort projekt i blinde. Hvert forløb starter med én arbejdsgang og et tal, vi kan måle, og hvert trin skal gøre sig fortjent til det næste.</p>', 1),
    ('<span class="when">30 minutes</span></div>\n        <h3>Discover</h3>\n        <p>You show us the workflow that eats your team\'s week. We ask how often it happens, who does it and which systems hold the data.</p>\n        <div class="out">You get an honest view of whether AI can help, and roughly how much.</div>',
     '<span class="when">30 minutter</span></div>\n        <h3>Afdæk</h3>\n        <p>I viser os den arbejdsgang, der sluger jeres teams uge. Vi spørger, hvor ofte den forekommer, hvem der udfører den, og hvilke systemer der har dataene.</p>\n        <div class="out">I får en ærlig vurdering af, om AI kan hjælpe, og cirka hvor meget.</div>', 1),

    ('<span class="when">1–2 weeks · no cost</span></div>\n        <h3>Proof</h3>\n        <p>Under an NDA and a data processing agreement, you send three past cases, for example a specification and the quote you sent. We return what our agent would have drafted, side by side with yours.</p>\n        <div class="out">You see the quality on your own documents before you spend anything.</div>',
     '<span class="when">1–2 uger · uden beregning</span></div>\n        <h3>Test</h3>\n        <p>Under en fortrolighedsaftale og en databehandleraftale sender I tre tidligere sager, for eksempel en specifikation og det tilbud, I sendte. Vi sender det udkast, vores agent ville have lavet, tilbage side om side med jeres.</p>\n        <div class="out">I ser kvaliteten på jeres egne dokumenter, før I bruger en krone.</div>', 1),
    ('<span class="when">4 weeks · fixed price</span></div>\n        <h3>Pilot</h3>\n        <p>We test on 25–30 of your past cases, then two or three of your people use it on live work, measured against targets we agree up front.</p>\n        <div class="out">Half the price is paid at the start, and half only if the targets are met.</div>',
     '<span class="when">4 uger · fast pris</span></div>\n        <h3>Pilotprojekt</h3>\n        <p>Vi tester på 25–30 af jeres tidligere sager, og derefter bruger to eller tre af jeres medarbejdere løsningen i det daglige arbejde, målt mod mål, vi aftaler på forhånd.</p>\n        <div class="out">Halvdelen af prisen betales ved start, og resten kun, hvis målene nås.</div>', 1),
    ('<span class="when">After the pilot</span></div>\n        <h3>Roll out</h3>\n        <p>We build it into your systems with access control, monitoring and approval steps, train your team and extend it site by site.</p>\n        <div class="out">You get a system in daily use, with support and ongoing improvement.</div>',
     '<span class="when">Efter pilotprojektet</span></div>\n        <h3>Udrul</h3>\n        <p>Vi bygger løsningen ind i jeres systemer med adgangsstyring, overvågning og godkendelsestrin, træner jeres team og udvider den lokation for lokation.</p>\n        <div class="out">I får et system i daglig brug, med support og løbende forbedringer.</div>', 1),
    ('From the first call to a result on your own documents: weeks, not months.', 'Fra første opkald til et resultat på jeres egne dokumenter: uger, ikke måneder.', 1),

    # why not chatgpt
    ('<div class="eyebrow">Why not just use ChatGPT?</div>\n      <h2>A chat window helps one person. We build a system your whole team can rely on.</h2>\n      <p class="lede">ChatGPT and Copilot are great for one-off tasks, and we use the same kind of models. The difference is everything around the model: where it runs, how it\'s tested, and who is responsible for it.</p>',
     '<div class="eyebrow">Hvorfor ikke bare bruge ChatGPT?</div>\n      <h2>Et chatvindue hjælper én person. Vi bygger et system, hele jeres team kan stole på.</h2>\n      <p class="lede">ChatGPT og Copilot er gode til enkeltopgaver, og vi bruger den samme slags modeller. Forskellen er alt det omkring modellen: hvor den kører, hvordan den testes, og hvem der har ansvaret.</p>', 1),
    ('aria-label="A chat assistant compared with a GoldenDane system"', 'aria-label="En chatassistent sammenlignet med et GoldenDane-system"', 1),
    ('<span role="columnheader">A chat assistant</span><span role="columnheader">A GoldenDane system</span>', '<span role="columnheader">En chatassistent</span><span role="columnheader">Et GoldenDane-system</span>', 1),
    ('<b role="rowheader">Where it works</b><span role="cell">In a chat window or one person\'s inbox. Someone asks, then copies the answer into the next system.</span><span role="cell">Inside your inbox, ERP or case system. Work flows in and out without copy-paste.</span>',
     '<b role="rowheader">Hvor den arbejder</b><span role="cell">I et chatvindue eller i én persons indbakke. Nogen spørger og kopierer derefter svaret over i det næste system.</span><span role="cell">Inde i jeres indbakke, ERP- eller sagssystem. Arbejdet flyder ind og ud uden copy-paste.</span>', 1),
    ('<b role="rowheader">Who runs it</b><span role="cell">A person, every time, when they remember to.</span><span role="cell">It runs by itself all day. Your team only handles what it flags.</span>',
     '<b role="rowheader">Hvem der kører den</b><span role="cell">En person, hver gang, når vedkommende husker det.</span><span role="cell">Den kører af sig selv hele dagen. Jeres team håndterer kun det, den markerer.</span>', 1),
    ('<b role="rowheader">How you know it\'s right</b><span role="cell">Only if someone checks every answer.</span><span role="cell">We measure accuracy on your own data before go-live, and keep measuring after.</span>',
     '<b role="rowheader">Hvordan I ved, den har ret</b><span role="cell">Kun hvis nogen tjekker hvert svar.</span><span role="cell">Vi måler nøjagtigheden på jeres egne data, før løsningen går i drift, og bliver ved med at måle bagefter.</span>', 1),
    ('<b role="rowheader">Your data</b><span role="cell">Depends on which account and settings each employee happens to use.</span><span role="cell">A signed data processing agreement, EU processing where possible, no training on your data, access control and an audit trail.</span>',
     '<b role="rowheader">Jeres data</b><span role="cell">Afhænger af, hvilken konto og hvilke indstillinger den enkelte medarbejder tilfældigvis bruger.</span><span role="cell">En underskrevet databehandleraftale, behandling i EU, hvor det er muligt, ingen træning på jeres data, adgangsstyring og fuld logning af, hvem der gjorde hvad.</span>', 1),
    ('<b role="rowheader">When something changes</b><span role="cell">The prompt quietly stops working.</span><span role="cell">We monitor it and fix it. One party is responsible: us.</span>',
     '<b role="rowheader">Når noget ændrer sig</b><span role="cell">Prompten holder stille og roligt op med at virke.</span><span role="cell">Vi overvåger og retter det. Én part har ansvaret: os.</span>', 1),
    ('<h3>Tested before trusted</h3><p>Every system is evaluated on a labelled sample of your own data, and you see the accuracy before it goes live.</p>',
     '<h3>Testet, før I stoler på det</h3><p>Hvert system evalueres på en stikprøve af jeres egne data med kendte svar, og I ser nøjagtigheden, før det går i drift.</p>', 1),
    ('<h3>Sources, always</h3><p>Every extracted value and answer links back to the page, paragraph or record it came from.</p>',
     '<h3>Altid med kilder</h3><p>Hver udtrukket værdi og hvert svar henviser til den side, det afsnit eller den post, det kommer fra.</p>', 1),
    ('<h3>People decide</h3><p>AI takes the first pass. Your team approves, corrects and stays accountable, with a full audit trail.</p>',
     '<h3>Mennesker beslutter</h3><p>AI tager første gennemgang. Jeres team godkender, retter og har stadig ansvaret, og alt bliver logget.</p>', 1),
    ('<h3>Your data stays yours</h3><p>Data handling agreed in writing before we start. Never used to train models for anyone else.</p>',
     '<h3>Jeres data forbliver jeres</h3><p>Datahåndteringen aftales skriftligt, før vi starter. Data bruges aldrig til at træne modeller for andre.</p>', 1),

    # team
    ('<div class="eyebrow">Who you\'ll work with</div>\n      <h2>Two engineers. No account managers in between.</h2>\n      <p class="lede">GoldenDane is a small, focused team from DTU, the Technical University of Denmark. The people you meet on the first call are the people who advise you, build your system and run it.</p>',
     '<div class="eyebrow">Dem, I arbejder med</div>\n      <h2>To ingeniører. Ingen mellemled.</h2>\n      <p class="lede">GoldenDane er et lille, fokuseret team fra DTU, Danmarks Tekniske Universitet. Dem, I møder i første opkald, er dem, der rådgiver jer, bygger jeres system og driver det.</p>', 1),
    ('<div class="role">Co-founder · CEO</div>', '<div class="role">Medstifter · CEO</div>', 1),
    ('<p>Soheil leads client work: he maps your workflow, redesigns it with your team, scopes the pilot and makes sure results are measured in hours and kroner, not buzzwords. Background in Human-Centered Artificial Intelligence at DTU.</p>\n          <p class="does">Your first call and your main contact.</p>',
     '<p>Soheil leder kundearbejdet: han kortlægger jeres arbejdsgang, tilrettelægger den på ny sammen med jeres team, afgrænser pilotprojektet og sørger for, at resultaterne måles i timer og kroner, ikke i buzzwords. Baggrund i Human-Centered Artificial Intelligence på DTU.</p>\n          <p class="does">Jeres første opkald og jeres faste kontakt.</p>', 1),
    ('<div class="role">Co-founder · CTO</div>', '<div class="role">Medstifter · CTO</div>', 1),
    ('<p>International Physics Olympiad medallist with a background in algorithms, applied mathematics and machine learning. Vadim designs, builds and runs the agents, from document pipelines to optimisation models.</p>\n          <p class="does">Builds, tests and runs your system.</p>',
     '<p>Medaljevinder ved Den Internationale Fysikolympiade med baggrund i algoritmer, anvendt matematik og machine learning. Vadim designer, bygger og driver agenterne, fra dokumentbehandling til optimeringsmodeller.</p>\n          <p class="does">Bygger, tester og driver jeres system.</p>', 1),
    ('<span><i aria-hidden="true"></i>Based in Lyngby, next to DTU</span>', '<span><i aria-hidden="true"></i>Baseret i Lyngby, tæt på DTU</span>', 1),
    ('<span><i aria-hidden="true"></i>Reply within one working day</span>', '<span><i aria-hidden="true"></i>Svar inden for én arbejdsdag</span>', 1),

    # faq heading
    ('<div class="eyebrow">Questions</div>\n      <h2>What people usually ask us.</h2>', '<div class="eyebrow">Spørgsmål</div>\n      <h2>Det spørger folk os typisk om.</h2>', 1),
    ('Something else? Write to <a class="link" href="mailto:hello@goldenda.com">hello@goldenda.com</a> or call',
     'Noget andet? Skriv til <a class="link" href="mailto:hello@goldenda.com">hello@goldenda.com</a> eller ring på', 1),

    # redesign section
    ('<div class="ho-tag">AI agents take</div>', '<div class="ho-tag">AI-agenter tager sig af</div>', 1),
    ('<li>Reading every order, email and document as it arrives</li>', '<li>At læse hver ordre, mail og hvert dokument, når det kommer ind</li>', 1),
    ('<li>Checking it against your price lists, stock, contracts and rules</li>', '<li>At tjekke det mod jeres prislister, lager, kontrakter og regler</li>', 1),
    ('<li>Drafting the entry, the reply or the summary, with sources</li>', '<li>At skrive udkast til indtastningen, svaret eller resuméet, med kilder</li>', 1),
    ("<li>Flagging anything that doesn't fit</li>", '<li>At markere alt, der ikke passer</li>', 1),
    ('<span class="ho-arrow">drafts, with sources <b>→</b></span>', '<span class="ho-arrow">udkast med kilder <b>→</b></span>', 1),
    ('<span class="ho-arrow back"><b>←</b> approvals and corrections</span>', '<span class="ho-arrow back"><b>←</b> godkendelser og rettelser</span>', 1),
    ('<div class="ho-tag">Your people keep</div>', '<div class="ho-tag">Jeres medarbejdere beholder</div>', 1),
    ('<li>Approving, correcting and signing off</li>', '<li>At godkende, rette og skrive under</li>', 1),
    ('<li>Handling exceptions and judgement calls</li>', '<li>At håndtere undtagelser og træffe vurderinger</li>', 1),
    ('<li>Talking to customers and suppliers</li>', '<li>At tale med kunder og leverandører</li>', 1),
    ('<li>Deciding how the rules change</li>', '<li>At beslutte, hvordan reglerne skal ændres</li>', 1),

    ('Why it matters: nearly three in four of the companies getting the most value from AI had redesigned their workflows, against about one in four of everyone else. Source: <a class="link" href="https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai" rel="noopener">McKinsey, The state of AI in 2026</a>',
     'Derfor betyder det noget: Næsten tre ud af fire af de virksomheder, der får mest ud af AI, havde redesignet deres arbejdsgange, mod omkring én ud af fire blandt alle andre. Kilde: <a class="link" href="https://www.mckinsey.com/capabilities/quantumblack/our-insights/the-state-of-ai" rel="noopener" hreflang="en">McKinsey, The state of AI in 2026 (på engelsk)</a>', 1),

    # contact
    ('<div class="eyebrow">Let\'s talk</div>\n      <h2>Which workflow eats your team\'s week?</h2>\n      <p class="lede">Tell us in two or three sentences. Here\'s what happens next:</p>',
     '<div class="eyebrow">Lad os tale sammen</div>\n      <h2>Hvilken arbejdsgang sluger jeres teams uge?</h2>\n      <p class="lede">Fortæl os det med to-tre sætninger. Det sker der bagefter:</p>', 1),
    ('<li><span>We reply within one working day and suggest a time.</span></li>\n        <li><span>A 30-minute call with both founders, on video or by phone.</span></li>\n        <li><span>If it\'s a fit, a proof on three of your past cases, then a fixed-price pilot proposal. If not, we tell you.</span></li>',
     '<li><span>Vi svarer inden for én arbejdsdag og foreslår et tidspunkt.</span></li>\n        <li><span>Et opkald på 30 minutter med begge stiftere, på video eller telefon.</span></li>\n        <li><span>Hvis det passer, en test på tre af jeres tidligere sager og derefter et tilbud på et pilotprojekt til fast pris. Hvis ikke, siger vi det.</span></li>', 1),
    ('mailto:hello@goldenda.com?subject=Workflow%20review', 'mailto:hello@goldenda.com?subject=Gennemgang%20af%20arbejdsgang', 1),
    ('id="copyEmail">Copy address</button>', 'id="copyEmail">Kopiér adresse</button>', 1),
    ('Prefer the phone? Call Soheil on', 'Foretrækker I telefonen? Ring til Soheil på', 1),
    ('<p class="small">GoldenDane ApS · CVR 46351789 · Stengårds Allé 78, 2800 Kongens Lyngby, Denmark</p>', '<p class="small">GoldenDane ApS · CVR 46351789 · Stengårds Allé 78, 2800 Kongens Lyngby</p>', 1),
    ('<h3>Request a workflow review</h3>', '<h3>Bed om en gennemgang af en arbejdsgang</h3>', 1),
    ('<label for="f-name">Your name</label>', '<label for="f-name">Dit navn</label>', 1),
    ('<label for="f-company">Company</label>', '<label for="f-company">Virksomhed</label>', 1),
    ('<label for="f-msg">Which task takes up your team\'s time?</label>', '<label for="f-msg">Hvilken opgave tager tid fra jeres team?</label>', 1),
    ('placeholder="e.g. We get 150 orders a week by email and type them into our ERP by hand."', 'placeholder="F.eks.: Vi får 150 ordrer om ugen på mail og taster dem ind i vores ERP i hånden."', 1),
    ('Send request <span class="arr"', 'Send forespørgsel <span class="arr"', 1),
    ('This opens a pre-filled email to hello@goldenda.com from your own mail app. See our <a href="privacy.html">privacy notice</a>.',
     'Knappen åbner en udfyldt mail til hello@goldenda.com i dit eget mailprogram. Se vores <a href="privatliv.html">privatlivspolitik</a>.', 1),
    ('Your mail app should open with the message ready to send. If nothing opened, copy your note and email it to <b>hello@goldenda.com</b>. We reply within one working day.',
     'Dit mailprogram skulle nu åbne med beskeden klar til at sende. Hvis intet åbnede, så kopiér din besked og send den til <b>hello@goldenda.com</b>. Vi svarer inden for én arbejdsdag.', 1),
    ('<b>Founding clients</b>\n        <p>We have room for three founding clients: founding-client pricing on an X-ray or pilot, and both founders with you all the way. In return, we ask for honest feedback and, if we deliver, a reference.</p>',
     '<b>Stiftende kunder</b>\n        <p>Vi har plads til tre stiftende kunder: en særlig pris på et X-ray eller pilotprojekt og begge stiftere med hele vejen. Til gengæld beder vi om ærlig feedback og, hvis vi leverer, en reference.</p>', 1),

    # footer
    ('<h4>Company</h4>', '<h4>Virksomhed</h4>', 1),
    ('<li>Stengårds Allé 78<br>2800 Kongens Lyngby, Denmark</li>', '<li>Stengårds Allé 78<br>2800 Kongens Lyngby</li>', 1),
    ('<h4>Explore</h4>', '<h4>Mere</h4>', 1),
    ('<li><a href="#what">What we do</a></li>\n        <li><a href="#services">Use cases</a></li>\n        <li><a href="process-xray.html">Sample Process X-ray</a></li>\n        <li><a href="#how">How we work</a></li>\n        <li><a href="privacy.html">Privacy</a></li>\n        <li><a href="da/" hreflang="da" lang="da">Dansk</a></li>',
     '<li><a href="#what">Det gør vi</a></li>\n        <li><a href="#services">Anvendelser</a></li>\n        <li><a href="../process-xray.html" hreflang="en">Eksempel på Process X-ray (engelsk)</a></li>\n        <li><a href="#how">Sådan arbejder vi</a></li>\n        <li><a href="privatliv.html">Privatliv</a></li>\n        <li><a href="../" hreflang="en" lang="en">English</a></li>', 1),
    ('<span>No cookies, no tracking on this site.</span>', '<span>Ingen cookies og ingen sporing på dette website.</span>', 1),
    ('<script src="assets/site.js?v=20261202b"></script>', '<script src="../assets/site.js?v=20261202b"></script>', 1),
    # repositioning (Dec 2026): advise, build, run; use cases; spec-to-quote demo
    ('<li><a href="#what">What we do</a></li>\n        <li><a href="#services">Use cases</a></li>\n        <li><a href="#how">How we work</a></li>\n        <li><a href="#team">Team</a></li>\n        <li><a href="#faq">FAQ</a></li>',
     '<li><a href="#what">Det gør vi</a></li>\n        <li><a href="#services">Anvendelser</a></li>\n        <li><a href="#how">Sådan arbejder vi</a></li>\n        <li><a href="#team">Team</a></li>\n        <li><a href="#faq">Spørgsmål</a></li>', 1),
    ('<div class="eyebrow">Operations consulting and AI agents · Copenhagen</div>',
     '<div class="eyebrow">Driftsrådgivning og AI-agenter · København</div>', 1),
    ('Specifications turned into quotes by hand. Orders typed into the ERP. Tenders read line by line. We help you redesign that work, then build and run the AI agents that take the first pass, with your people approving every result.',
     'Specifikationer, der omsættes til tilbud i hånden. Ordrer, der tastes ind i ERP-systemet. Udbud, der læses linje for linje. Vi hjælper jer med at tilrettelægge arbejdet på ny og bygger og driver derefter de AI-agenter, der tager første gennemgang, mens jeres medarbejdere godkender hvert resultat.', 1),
    ('You talk directly to <b>Soheil and Vadim</b>, the two DTU engineers who redesign the work with you, build the agents and run them.',
     'I taler direkte med <b>Soheil og Vadim</b>, de to DTU-ingeniører, der tilrettelægger arbejdet med jer, bygger agenterne og driver dem.', 1),
    ('<span class="tag ok">Matched</span>',
     '<span class="tag ok">Matchet</span>', 5),
    ('<span class="tag check">Check</span>',
     '<span class="tag check">Tjek</span>', 3),
    ('Flagged for a person',
     'Markeret til en person', 2),
    ('>Spec → quote<span',
     '>Spec → tilbud<span', 1),
    ('Specification → quote</span><span>11:05</span>',
     'Specifikation → tilbud</span><span>11:05</span>', 1),
    ('Luminaire schedule, office building · rev C',
     'Armaturliste, kontorbyggeri · rev. C', 1),
    ('18 pages · read in 40 s',
     '18 sider · læst på 40 s', 1),
    ('L1 · Recessed downlight 24 W, 3000 K, IP44<span class="sku">Your range: DL-240 · brand A</span></span><span class="q">120 pcs</span>',
     'L1 · Indbygningsdownlight 24 W, 3000 K, IP44<span class="sku">Jeres sortiment: DL-240 · brand A</span></span><span class="q">120 stk.</span>', 1),
    ('L2 · Linear pendant 40 W, UGR &lt; 19, DALI<span class="sku">Your range: LP-1200 · brand B</span></span><span class="q">64 pcs</span>',
     'L2 · Lineær pendel 40 W, UGR &lt; 19, DALI<span class="sku">Jeres sortiment: LP-1200 · brand B</span></span><span class="q">64 stk.</span>', 1),
    ('L3 · Emergency exit sign, 3 h<span class="sku">No exact match · 2 alternatives</span></span><span class="q">18 pcs</span>',
     'L3 · Nødudgangsskilt, 3 t<span class="sku">Intet præcist match · 2 alternativer</span></span><span class="q">18 stk.</span>', 1),
    ('L3 needs 3 hours on battery. Offer EX-30 (3 h, brand A), with EX-20 (2 h, lower price) as an alternative?',
     'L3 kræver 3 timers batteridrift. Tilbyd EX-30 (3 t, brand A) med EX-20 (2 t, lavere pris) som alternativ?', 1),
    ('↳ Specification p. 6 §2.4 · Data sheets EX-30, EX-20',
     '↳ Specifikation s. 6 §2.4 · Datablade EX-30, EX-20', 1),
    ('<b>3</b> positions · <b>1</b> needs a human · draft quote ready',
     '<b>3</b> positioner · <b>1</b> kræver en person · tilbudsudkast klar', 1),
    ('<button class="approve" type="button" data-done="Approved ✓" data-note="Draft quote approved · sent to your quoting system · logged">Approve quote</button>',
     '<button class="approve" type="button" data-done="Godkendt ✓" data-note="Tilbudsudkastet er godkendt · sendt til jeres tilbudssystem · logget">Godkend tilbud</button>', 1),
    ('    <div class="section-head">\n      <div class="eyebrow">What we do</div>\n      <h2>We redesign the work, then build and run the agents that do it with your people.</h2>\n      <p class="lede">The largest consultancies now give their biggest clients the same advice: AI pays off when the workflow is redesigned around it, so agents and people each do what they do best. We bring that to mid-sized companies from start to finish: we advise, we build, and we run what we build, one workflow at a time.</p>\n    </div>\n',
     '    <div class="section-head">\n      <div class="eyebrow">Det gør vi</div>\n      <h2>Vi tilrettelægger arbejdet på ny og bygger og driver de agenter, der løser det sammen med jeres medarbejdere.</h2>\n      <p class="lede">De største konsulenthuse giver nu deres største kunder det samme råd: AI betaler sig, når arbejdsgangen bliver tilrettelagt omkring den, så agenter og mennesker hver gør det, de er bedst til. Vi tager den tilgang til mellemstore virksomheder hele vejen: Vi rådgiver, vi bygger, og vi driver det, vi bygger, én arbejdsgang ad gangen.</p>\n    </div>\n', 1),
    ('    <div class="process pillars">\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">1</span><span class="when">Advise</span></div>\n        <h3>Redesign the work</h3>\n        <p>We map how the work really runs, with the people who do it and the data your systems already hold. Then we decide together which steps an agent takes, where a person decides, and which steps nobody needs any more.</p>\n        <div class="out">You get a redesigned workflow and a business case in hours and kroner.</div>\n      </div>\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">2</span><span class="when">Build</span></div>\n        <h3>Build the agents</h3>\n        <p>Agents that read documents and emails, check them against your data and rules, and draft the entry, the reply or the quote. We start with the simplest design that works and test it on your own past cases.</p>\n        <div class="out">You see the accuracy on your own data before anyone relies on it.</div>\n      </div>\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">3</span><span class="when">Run</span></div>\n        <h3>Deploy and run them</h3>\n        <p>We connect the agents to your ERP, CRM and inbox, with access control, approval steps and a log of every action. We train your team, monitor the results and keep improving them.</p>\n        <div class="out">You get a system in daily use, and one party responsible for it: us.</div>\n      </div>\n    </div>\n',
     '    <div class="process pillars">\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">1</span><span class="when">Rådgivning</span></div>\n        <h3>Tilrettelæg arbejdet på ny</h3>\n        <p>Vi kortlægger, hvordan arbejdet reelt foregår, sammen med dem, der udfører det, og ud fra de data, jeres systemer allerede har. Derefter beslutter vi sammen, hvilke trin en agent tager, hvor et menneske beslutter, og hvilke trin ingen har brug for længere.</p>\n        <div class="out">I får en ny arbejdsgang og en business case i timer og kroner.</div>\n      </div>\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">2</span><span class="when">Udvikling</span></div>\n        <h3>Byg agenterne</h3>\n        <p>Agenter, der læser dokumenter og mails, tjekker dem mod jeres data og regler og skriver udkast til indtastningen, svaret eller tilbuddet. Vi starter med det enkleste design, der virker, og tester det på jeres egne tidligere sager.</p>\n        <div class="out">I ser nøjagtigheden på jeres egne data, før nogen stoler på den.</div>\n      </div>\n      <div class="stage reveal">\n        <div class="stage-top"><span class="stage-n">3</span><span class="when">Drift</span></div>\n        <h3>Sæt dem i drift</h3>\n        <p>Vi kobler agenterne på jeres ERP, CRM og indbakke med adgangsstyring, godkendelsestrin og en log over hver handling. Vi træner jeres team, overvåger resultaterne og forbedrer dem løbende.</p>\n        <div class="out">I får et system i daglig brug og én part, der har ansvaret: os.</div>\n      </div>\n    </div>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h10l4 4v14H5z"/><path d="M15 3v4h4M8 11h4M8 15h4M14.5 14.5l1.5 1.5 2.5-3"/></svg></i>01 · Specifications and quotes</div>\n        <h3>From specification to draft quote.</h3>\n        <ul>\n          <li><span>Reads specifications, luminaire and equipment schedules, drawings and RFQs.</span></li>\n          <li><span>Matches each requirement to your range, across brands, with alternatives where nothing fits exactly.</span></li>\n          <li><span>Drafts the quote for your engineer or estimator to check and approve.</span></li>\n        </ul>\n        <p class="for"><b>For</b> manufacturers and suppliers that quote: lighting, building products, industrial equipment.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M5 3h10l4 4v14H5z"/><path d="M15 3v4h4M8 11h4M8 15h4M14.5 14.5l1.5 1.5 2.5-3"/></svg></i>01 · Specifikationer og tilbud</div>\n        <h3>Fra specifikation til tilbudsudkast.</h3>\n        <ul>\n          <li><span>Læser specifikationer, armatur- og udstyrslister, tegninger og forespørgsler.</span></li>\n          <li><span>Matcher hvert krav med jeres sortiment på tværs af brands, med alternativer, hvor intet passer præcist.</span></li>\n          <li><span>Skriver tilbudsudkastet, som jeres ingeniør eller kalkulatør tjekker og godkender.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> producenter og leverandører, der giver tilbud: belysning, byggevarer, industriudstyr.</p>\n      </article>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/></svg></i>02 · Tenders and bids</div>\n        <h3>Hundreds of pages, checked in minutes.</h3>\n        <ul>\n          <li><span>Tenders, contracts, change orders and framework agreements.</span></li>\n          <li><span>Every requirement, quantity and deviation, linked to the exact page.</span></li>\n          <li><span>A compliance list, a pricing basis and draft answers from your own references.</span></li>\n        </ul>\n        <p class="for"><b>For</b> construction, engineering, facility services and consultancies.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M6 3h9l4 4v14H6z"/><path d="M14 3v5h5M9 13h7M9 17h5"/></svg></i>02 · Udbud og bud</div>\n        <h3>Hundredvis af sider, tjekket på minutter.</h3>\n        <ul>\n          <li><span>Udbud, kontrakter, ændringsordrer og rammeaftaler.</span></li>\n          <li><span>Hvert krav, hver mængde og hver afvigelse med henvisning til den præcise side.</span></li>\n          <li><span>En kravliste, et prisgrundlag og svarudkast ud fra jeres egne referencer.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> byggeri, rådgivende ingeniører, facility services og konsulentvirksomheder.</p>\n      </article>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v16H4zM4 9h16M9 9v11"/></svg></i>03 · Orders and invoices</div>\n        <h3>From inbox to ERP, without retyping.</h3>\n        <ul>\n          <li><span>Reads orders, quotes and invoices from email and PDF.</span></li>\n          <li><span>Matches customers, items and prices against your own master data.</span></li>\n          <li><span>Posts clean orders to your ERP and sends the exceptions to a person.</span></li>\n        </ul>\n        <p class="for"><b>For</b> distributors, wholesalers, manufacturers and finance teams.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M4 4h16v16H4zM4 9h16M9 9v11"/></svg></i>03 · Ordrer og fakturaer</div>\n        <h3>Fra indbakke til ERP, uden at taste igen.</h3>\n        <ul>\n          <li><span>Læser ordrer, tilbud og fakturaer fra mail og PDF.</span></li>\n          <li><span>Matcher kunder, varer og priser med jeres egne stamdata.</span></li>\n          <li><span>Lægger rene ordrer i jeres ERP og sender undtagelserne til en person.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> grossister, distributører, producenter og økonomiafdelinger.</p>\n      </article>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/></svg></i>04 · Customer emails</div>\n        <h3>Replies drafted from your own policies.</h3>\n        <ul>\n          <li><span>Sorts incoming email by topic and urgency.</span></li>\n          <li><span>Drafts answers using your order data, policies and tone of voice.</span></li>\n          <li><span>Nothing is sent until someone on your team approves it.</span></li>\n        </ul>\n        <p class="for"><b>For</b> customer service at distributors and manufacturers, and property owners.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><path d="M3 6h18v12H3z"/><path d="M3 7l9 6 9-6"/></svg></i>04 · Kundemails</div>\n        <h3>Svarudkast ud fra jeres egne regler.</h3>\n        <ul>\n          <li><span>Sorterer indgående mails efter emne og hast.</span></li>\n          <li><span>Skriver svarudkast ud fra jeres ordredata, regler og tone.</span></li>\n          <li><span>Intet bliver sendt, før en fra jeres team har godkendt det.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> kundeservice hos distributører og producenter samt ejendomsejere.</p>\n      </article>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/></svg></i>05 · Product and customer data</div>\n        <h3>One trusted view across systems.</h3>\n        <ul>\n          <li><span>Matches products, customers and suppliers across ERPs, CRMs and brands.</span></li>\n          <li><span>Flags duplicates and conflicts instead of guessing.</span></li>\n          <li><span>Your people approve every merge, so the result can be trusted.</span></li>\n        </ul>\n        <p class="for"><b>For</b> groups built through acquisitions, and anyone moving to a new system.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><ellipse cx="12" cy="6" rx="7" ry="3"/><path d="M5 6v12c0 1.7 3.1 3 7 3s7-1.3 7-3V6M5 12c0 1.7 3.1 3 7 3s7-1.3 7-3"/></svg></i>05 · Produkt- og kundedata</div>\n        <h3>Ét pålideligt overblik på tværs af systemer.</h3>\n        <ul>\n          <li><span>Matcher produkter, kunder og leverandører på tværs af ERP- og CRM-systemer og brands.</span></li>\n          <li><span>Markerer dubletter og modstrid i stedet for at gætte.</span></li>\n          <li><span>Jeres medarbejdere godkender hver sammenlægning, så resultatet er til at stole på.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> koncerner bygget gennem opkøb og alle, der skifter til et nyt system.</p>\n      </article>\n', 1),
    ('      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="13" rx="2"/><path d="M8 7h8M8 10.5h5M10 16l-1 5 3-2 3 2-1-5"/></svg></i>06 · Documentation and compliance</div>\n        <h3>Certificates and paperwork, assembled and checked.</h3>\n        <ul>\n          <li><span>Collects data sheets, certificates and declarations for each order or project.</span></li>\n          <li><span>Checks them against the customer\'s requirements and flags what\'s missing or out of date.</span></li>\n          <li><span>Assembles the documentation package for a person to sign off.</span></li>\n        </ul>\n        <p class="for"><b>For</b> manufacturers, construction and installation companies.</p>\n      </article>\n',
     '      <article class="svc reveal">\n        <div class="svc-k"><i><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" aria-hidden="true"><rect x="4" y="3" width="16" height="13" rx="2"/><path d="M8 7h8M8 10.5h5M10 16l-1 5 3-2 3 2-1-5"/></svg></i>06 · Dokumentation og compliance</div>\n        <h3>Certifikater og papirer, samlet og tjekket.</h3>\n        <ul>\n          <li><span>Samler datablade, certifikater og erklæringer til hver ordre eller hvert projekt.</span></li>\n          <li><span>Tjekker dem mod kundens krav og markerer, hvad der mangler eller er forældet.</span></li>\n          <li><span>Samler dokumentationspakken, som en person skriver under på.</span></li>\n        </ul>\n        <p class="for"><b>Til</b> producenter, byggeri og installationsvirksomheder.</p>\n      </article>\n', 1),
    ('    <div class="section-head">\n      <div class="eyebrow">Where agents help</div>\n      <h2>Agents take the first pass. Your team keeps the final say.</h2>\n      <p class="lede">These are the workflows we redesign most often. In each one, the agents work inside the systems you already use, flag anything they aren\'t sure about, and link every answer to where it came from.</p>\n    </div>\n',
     '    <div class="section-head">\n      <div class="eyebrow">Her hjælper agenterne</div>\n      <h2>Agenterne tager første gennemgang. Jeres team har stadig det sidste ord.</h2>\n      <p class="lede">Det er de arbejdsgange, vi oftest tilrettelægger på ny. I hver af dem arbejder agenterne i de systemer, I allerede bruger, markerer alt, de er i tvivl om, og viser, hvor hvert svar kommer fra.</p>\n    </div>\n', 1),
    ('<h3>Manufacturers that quote</h3><p>Specifications and RFQs matched to your range across brands, and a draft quote for your engineer to approve.</p>',
     '<h3>Producenter, der giver tilbud</h3><p>Specifikationer og forespørgsler matchet med jeres sortiment på tværs af brands og et tilbudsudkast, som jeres ingeniør godkender.</p>', 1),
    ('<h3>Engineering and IT consultancies</h3><p>Bids drafted from your own references and past projects, with every tender requirement tracked to an answer.</p>',
     '<h3>Rådgivende ingeniør- og IT-virksomheder</h3><p>Tilbud skrevet ud fra jeres egne referencer og tidligere projekter, med hvert krav i udbuddet sporet til et svar.</p>', 1),
    ('Operations consulting and AI agents. We redesign one workflow at a time, then build and run the agents that do it with your people, proven on your own data first.',
     'Driftsrådgivning og AI-agenter. Vi tilrettelægger én arbejdsgang ad gangen og bygger og driver derefter de agenter, der løser den sammen med jeres medarbejdere, bevist på jeres egne data først.', 1),
]

errors = []
for en, da, n in R:
    c = out.count(en)
    if c != n:
        errors.append(f"expected {n}, found {c}: {en[:90]!r}")
        continue
    out = out.replace(en, da)

# FAQ answers: replace each <details> block in order
faq_blocks = re.findall(r"<details><summary>.*?</summary><p>.*?</p></details>", out)
if len(faq_blocks) != len(FAQ):
    errors.append(f"expected {len(FAQ)} FAQ items, found {len(faq_blocks)}")
else:
    for block, (q, a) in zip(faq_blocks, FAQ):
        out = out.replace(block, f"<details><summary>{q}</summary><p>{a}</p></details>", 1)

# Files referenced from the page body (e.g. founder photos) live one level up.
out = out.replace('src="assets/', 'src="../assets/')

if errors:
    sys.exit("Danish build stopped. index.html text changed:\n  " + "\n  ".join(errors))

(ROOT / "da").mkdir(exist_ok=True)
(ROOT / "da" / "index.html").write_text(out, encoding="utf-8")
print("Wrote da/index.html")
