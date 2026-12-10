"""Extra buyer-intent pages for K-Beauty Export Radar: free calculators and short guides.

Each entry: slug, title, description, h1, body HTML, CTA key. Rendered by build_site.py.
Content is a summary of official guidance as of December 2026, with links to the sources.
"""

def li(items):
    return "<ul>" + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def src(url, label):
    return f'<a href="{url}" rel="nofollow">{label}</a>'

CALC_JS = r"""
<div class="tool">
<div class="row"><label>Selling market</label><select id="mk">
<option value="US">United States (USD)</option><option value="UK" selected>United Kingdom (GBP)</option><option value="DE">Germany (EUR)</option>
<option value="FR">France (EUR)</option><option value="NL">Netherlands (EUR)</option><option value="PL">Poland (PLN)</option>
<option value="CA">Canada (CAD)</option><option value="AU">Australia (AUD)</option></select></div>
<div class="row"><label>Supplier price per unit (USD)</label><input id="sp" type="number" step="0.01" value="4.20"></div>
<div class="row"><label>Freight &amp; insurance per unit (USD)</label><input id="fr" type="number" step="0.01" value="0.90"></div>
<div class="row"><label>1 USD = ? local currency</label><input id="fx" type="number" step="0.001"></div>
<div class="row"><label>Import duty / tariff %</label><input id="du" type="number" step="0.1"></div>
<div class="row"><label>VAT / GST included in your shelf price %</label><input id="vt" type="number" step="0.1"></div>
<div class="row"><label>Selling price (local, as shown to shoppers)</label><input id="pr" type="number" step="0.01"></div>
<div class="row"><label>Marketplace fee %</label><input id="fe" type="number" step="0.1" value="15"></div>
<div class="row"><label>Fulfilment per unit (local)</label><input id="fu" type="number" step="0.01"></div>
<div class="row"><label>Ad spend per unit (local)</label><input id="ad" type="number" step="0.01"></div>
<div class="out" id="out"></div>
<p class="small">Assumes you are registered for VAT/GST where it applies (import tax reclaimed, profit on the ex-tax price). Starting values are December 2026 examples — replace them with your own.</p>
</div>
<script>
const P={US:[1,12.5,0,18.99,3.80,1.20,'$'],UK:[0.79,0,20,16.99,3.10,1.00,'£'],DE:[0.92,0,19,18.99,3.40,1.10,'€'],FR:[0.92,0,20,18.99,3.40,1.10,'€'],
NL:[0.92,0,21,18.99,3.40,1.10,'€'],PL:[3.95,0,23,79.99,14,4.5,'zł '],CA:[1.42,0,0,25.99,5.20,1.60,'C$'],AU:[1.46,0,10,27.99,5.80,1.80,'A$']};
const $=id=>document.getElementById(id);let sym='£';
function fill(){const p=P[$('mk').value];[$('fx').value,$('du').value,$('vt').value,$('pr').value,$('fu').value,$('ad').value]=p.slice(0,6);sym=p[6];
$('fe').value=($('mk').value==='US'&&p[3]<=10)?8:15;calc();}
function calc(){const n=id=>parseFloat($(id).value)||0;const landed=(n('sp')+n('fr'))*n('fx')*(1+n('du')/100);
const net=n('pr')/(1+n('vt')/100), fee=n('pr')*n('fe')/100, profit=net-fee-n('fu')-n('ad')-landed;
const be=(landed+n('fu')+n('ad'))/(1/(1+n('vt')/100)-n('fe')/100);const f=v=>sym+v.toFixed(2);
$('out').innerHTML=`<div><span>Landed cost</span><b>${f(landed)}</b></div><div><span>Profit per unit</span><b class="${profit<0?'down':'up'}">${f(profit)}</b></div>`+
`<div><span>Margin on net price</span><b>${net?((profit/net)*100).toFixed(1)+'%':'–'}</b></div><div><span>Break-even price</span><b>${isFinite(be)&&be>0?f(be):'–'}</b></div>`;}
document.querySelectorAll('.tool input').forEach(i=>i.addEventListener('input',calc));$('mk').addEventListener('change',fill);fill();
</script>"""

FEE_JS = r"""
<div class="tool">
<div class="row"><label>Landed cost per unit ($)</label><input id="lc" type="number" step="0.01" value="5.10"></div>
<div class="row"><label>Ad spend per unit ($)</label><input id="ad" type="number" step="0.01" value="1.20"></div>
<table class="ft"><tr><th>Channel</th><th>Price ($)</th><th>Fulfilment / shipping ($)</th><th>Profit</th><th>Margin</th></tr>
<tr><td>Amazon (FBA)</td><td><input id="pa" type="number" step="0.01" value="18.99"></td><td><input id="fa" type="number" step="0.01" value="3.80"></td><td id="ra"></td><td id="ma"></td></tr>
<tr><td>TikTok Shop</td><td><input id="pt" type="number" step="0.01" value="16.99"></td><td><input id="ft" type="number" step="0.01" value="4.50"></td><td id="rt"></td><td id="mt"></td></tr>
<tr><td>Etsy</td><td><input id="pe" type="number" step="0.01" value="19.99"></td><td><input id="fe" type="number" step="0.01" value="4.80"></td><td id="re"></td><td id="me"></td></tr>
<tr><td>Shopify (own store)</td><td><input id="ps" type="number" step="0.01" value="21.00"></td><td><input id="fs" type="number" step="0.01" value="5.50"></td><td id="rs"></td><td id="ms"></td></tr></table>
<div class="row"><label>TikTok creator commission %</label><input id="cc" type="number" step="0.5" value="15"></div>
<p class="small">Fee assumptions (US, December 2026, check current rates): Amazon Beauty referral 8% up to $10, 15% above ($0.30 minimum); TikTok Shop referral 8% (reported change from 6% in Aug 2026) plus creator commission; Etsy 6.5% transaction + 3% + $0.25 processing + $0.20 listing; Shopify 2.9% + $0.30 processing + $0.40 plan cost per order.</p>
</div>
<script>
const $=id=>document.getElementById(id);const n=id=>parseFloat($(id).value)||0;
function show(k,p,profit){$('r'+k).innerHTML=`<b class="${profit<0?'down':'up'}">$${profit.toFixed(2)}</b>`;$('m'+k).textContent=p?((profit/p)*100).toFixed(1)+'%':'–';}
function calc(){const base=n('lc')+n('ad');
let p=n('pa');show('a',p,p-Math.max(0.30,p*(p<=10?0.08:0.15))-n('fa')-base);
p=n('pt');show('t',p,p*(1-0.08-n('cc')/100)-n('ft')-base);
p=n('pe');show('e',p,p*(1-0.065-0.03)-0.25-0.20-n('fe')-base);
p=n('ps');show('s',p,p*(1-0.029)-0.30-0.40-n('fs')-base);}
document.querySelectorAll('.tool input').forEach(i=>i.addEventListener('input',calc));calc();
</script>"""

GUIDES = [
    dict(slug="landed-cost-calculator.html", cta="planner",
         title="Free Landed Cost & Profit Calculator for Korean Skincare Imports (2026)",
         desc="Free calculator: landed cost, profit per unit, margin and break-even price for Korean skincare sold in the US, UK, EU, Canada or Australia.",
         h1="Free landed cost & profit calculator for Korean skincare",
         lead="Work out what one unit of Korean skincare really costs once it lands, and what you keep after VAT or GST, marketplace fees, fulfilment and ads. Change any number; results update instantly.",
         body=CALC_JS + "<h2>How the numbers are worked out</h2>" + li([
             "<b>Landed cost</b> = (supplier price + freight) × exchange rate × (1 + duty).",
             "<b>Net price</b> = shelf price ÷ (1 + VAT/GST). Marketplace fee is charged on the full shelf price.",
             "<b>Profit</b> = net price − marketplace fee − fulfilment − ads − landed cost.",
             "<b>Break-even price</b> is the shelf price at which profit is zero.",
         ]) + "<p>Need this for 20 products at once, supplier MOQ tiers and a compliance checklist for your market? That's what the full planner does.</p>"),
    dict(slug="amazon-tiktok-etsy-fee-calculator.html", cta="margin",
         title="Amazon vs TikTok Shop vs Etsy vs Shopify Fee Calculator for Beauty Sellers (2026)",
         desc="Free calculator comparing profit per unit for beauty products on Amazon, TikTok Shop, Etsy and Shopify after fees, creator commission and fulfilment.",
         h1="Amazon vs TikTok Shop vs Etsy vs Shopify: which pays beauty sellers more?",
         lead="Enter one product's landed cost and the price you'd charge on each channel. The calculator takes off each marketplace's fees, creator commission, fulfilment and ads, and shows what you keep.",
         body=FEE_JS + "<h2>What usually decides the winner</h2>" + li([
             "<b>Amazon Beauty</b> charges 8% on items priced $10 or less and 15% above, so a $9.99 item and a $10.99 item are very different.",
             "<b>TikTok Shop</b> has a lower referral fee, but creator affiliate commissions (often 15–25% in beauty) usually cost more than the fee itself.",
             "<b>Etsy</b> is about 10% in fees on a typical order, plus 12–15% on sales that come through Offsite Ads.",
             "<b>Your own store</b> has the lowest fees, but you pay for every visitor through ads or content.",
         ])),
    dict(slug="us-tariff-korean-cosmetics.html", cta="US",
         title="US Tariff on Korean Cosmetics in 2026: What Importers Pay",
         desc="How US import duty works for Korean skincare and cosmetics in 2026: KORUS FTA, the additional tariff on Korean goods, de minimis and what to check before ordering.",
         h1="US tariff on Korean cosmetics (December 2026)",
         lead="Short version: the regular US duty on most Korean-origin cosmetics is 0% under the KORUS free trade agreement, but an additional tariff on goods from South Korea applies on top. Check the current rate for your exact HS code before you price.",
         body="<h2>The layers that make up your duty</h2>" + li([
             "<b>Regular (MFN) duty:</b> many cosmetic and skincare HS codes (3304) have low or zero general rates, and KORUS removes duty on qualifying Korean-origin goods with an origin declaration.",
             "<b>Additional tariff on Korean goods:</b> since July 2026 an additional tariff has applied to most goods from South Korea. Reported rates are 10%–12.5% depending on the product, and the measure has been under legal challenge. Treat it as a variable in your pricing.",
             "<b>No de minimis for commercial shipments:</b> the $800 duty-free exemption no longer covers commercial imports, so small parcels can be dutiable too.",
         ]) + "<h2>Before you order</h2>" + li([
             f"Look up your HS code on the {src('https://hts.usitc.gov/','US Harmonized Tariff Schedule')} and ask a customs broker which additional duties apply on the day you import.",
             "Ask the supplier for a certificate or statement of origin so the KORUS rate applies.",
             "Run your margin at more than one tariff rate (for example 0%, 12.5% and 15%) so a change doesn't turn a product unprofitable.",
         ]) + "<p class='small'>Summary as of December 2026, not customs or legal advice. Tariff rules are changing quickly.</p>"),
    dict(slug="fda-mocra-korean-skincare.html", cta="US",
         title="FDA MoCRA Checklist for Selling Korean Skincare in the US (2026)",
         desc="What MoCRA means for importers of Korean skincare: facility registration, product listing, safety substantiation, adverse events, labelling and sunscreen rules.",
         h1="MoCRA checklist for selling Korean skincare in the US",
         lead="The Modernization of Cosmetics Regulation Act (MoCRA) gave the FDA new powers over cosmetics. Here is what an importer or reseller of Korean skincare needs to sort out, in plain English.",
         body=li([
             "<b>Facility registration &amp; product listing</b> — the manufacturing facility must be registered and each product listed with FDA. Small businesses (under $1M average annual US cosmetic sales) are exempt from these two steps, but not from the ones below.",
             "<b>Safety substantiation</b> — the responsible person must hold adequate evidence that each product is safe. Ask your Korean supplier for safety and ingredient data.",
             "<b>Adverse event reporting</b> — serious adverse events must be reported to FDA within 15 business days, and the label must give a US address, phone number or website for reports.",
             "<b>English labelling</b> — identity, net quantity in metric and US units, ingredients in descending order, the manufacturer or distributor, warnings and country of origin.",
             "<b>Sunscreens are drugs</b> — products with SPF claims are over-the-counter drugs in the US. Most Korean sunscreens use UV filters that are not permitted in the US.",
             "<b>Watch the claims</b> — acne treatment, hair-loss or whitening claims can make a product a drug.",
         ]) + f"<p>Official source: {src('https://www.fda.gov/cosmetics/cosmetics-laws-regulations/modernization-cosmetics-regulation-act-2022-mocra','FDA — MoCRA')}.</p><p class='small'>Summary as of December 2026, not legal advice.</p>"),
    dict(slug="uk-eu-cosmetics-import-checklist.html", cta="UK",
         title="UK & EU Cosmetics Import Checklist for Korean Skincare Sellers (2026)",
         desc="Responsible Person, safety report, SCPN and CPNP notification, labelling and FTA origin rules for selling Korean cosmetics in Great Britain and the EU.",
         h1="UK & EU checklist for selling Korean cosmetics",
         lead="Great Britain and the EU both require a named Responsible Person, a safety assessment and a product notification before a cosmetic can be sold. Here is the short list.",
         body="<h2>Great Britain</h2>" + li([
             f"<b>UK Responsible Person</b> with a UK address — you or a service provider ({src('https://www.gov.uk/guidance/making-cosmetic-products-available-to-consumers-in-great-britain','GOV.UK')}).",
             "<b>Safety assessment</b> by a qualified assessor before sale, and a <b>Product Information File</b> kept available to authorities.",
             f"<b>SCPN notification</b> of each product before it goes on sale ({src('https://www.gov.uk/guidance/submit-a-cosmetic-product-notification','Submit Cosmetic Product Notifications')}).",
             "<b>English label</b> with the Responsible Person's name and address, INCI ingredients, contents, batch, durability or PAO, precautions and country of origin.",
         ]) + "<h2>European Union</h2>" + li([
             f"<b>EU Responsible Person</b>, <b>Cosmetic Product Safety Report</b> and <b>Product Information File</b> under Regulation (EC) 1223/2009 ({src('https://single-market-economy.ec.europa.eu/sectors/cosmetics_en','European Commission')}).",
             "<b>CPNP notification</b> of each product before sale.",
             "<b>Labels in the local language(s)</b> of every country you sell in.",
         ]) + "<h2>Both</h2>" + li(["Ask the supplier for an origin statement so the 0% UK-Korea / EU-Korea FTA rate applies.",
                                       "Some marketplaces ask for invoices or safety documents before you can list beauty products."]) +
         "<p class='small'>Summary as of December 2026, not legal advice.</p>"),
    dict(slug="health-canada-cosmetic-notification.html", cta="CA",
         title="Selling Korean Skincare in Canada: Health Canada Cosmetic Notification & Labelling (2026)",
         desc="Cosmetic Notification Form, Ingredient Hotlist, bilingual labels, sunscreen licensing, CKFTA origin and GST for Korean skincare sold in Canada.",
         h1="Selling Korean skincare in Canada: the checklist",
         lead="Canada's rules are lighter than the EU's, but there are still steps to take before and right after your first sale.",
         body=li([
             f"<b>Cosmetic Notification Form</b> — notify Health Canada of each cosmetic within 10 days after you first sell it ({src('https://www.canada.ca/en/health-canada/services/cosmetics/cosmetic-notification-form.html','Health Canada')}).",
             f"<b>Cosmetic Ingredient Hotlist</b> — check every ingredient against the list of prohibited and restricted ingredients ({src('https://www.canada.ca/en/health-canada/services/consumer-product-safety/cosmetics/cosmetic-ingredient-hotlist-prohibited-restricted-ingredients.html','Hotlist')}).",
             "<b>Bilingual labels</b> — identity, net quantity, directions and warnings in English and French, INCI ingredients and the Canadian dealer's name and address.",
             "<b>Sunscreens and therapeutic claims</b> need a DIN or NPN; most Korean sunscreens are not licensed in Canada.",
             "<b>CKFTA</b> — Korean-origin cosmetics usually enter duty-free with an origin statement. Import GST (5%) can be reclaimed once you're registered.",
         ]) + "<p class='small'>Summary as of December 2026, not legal advice.</p>"),
    dict(slug="australia-aicis-cosmetics-import.html", cta="AU",
         title="Importing Korean Skincare into Australia: AICIS, TGA and Labelling (2026)",
         desc="AICIS importer registration, TGA rules for sunscreens, the ACCC ingredient labelling standard, KAFTA origin and GST for Korean skincare imports to Australia.",
         h1="Importing Korean skincare into Australia: the checklist",
         lead="Australia has three regulators to think about for cosmetics: AICIS for the chemicals, the TGA for anything therapeutic, and the ACCC for labelling.",
         body=li([
             f"<b>AICIS registration</b> — businesses importing cosmetics must register with AICIS before importing and keep records ({src('https://www.industrialchemicals.gov.au/business/register-my-business','AICIS')}).",
             f"<b>TGA</b> — primary sunscreens and products with therapeutic claims are therapeutic goods and must be on the ARTG ({src('https://www.tga.gov.au/products/sunscreens','TGA')}).",
             f"<b>Ingredient labelling standard</b> — a full ingredient list in descending order on the container or packaging ({src('https://www.productsafety.gov.au/product-safety-laws/legislation/mandatory-standards/cosmetics-ingredients-labelling','ACCC')}).",
             "<b>Country of origin and metric net quantity</b> on the label.",
             "<b>KAFTA</b> — Korean-origin cosmetics usually enter duty-free with an origin declaration. GST registration is required from A$75,000 turnover and lets you reclaim import GST.",
         ]) + "<p class='small'>Summary as of December 2026, not legal advice.</p>"),
    dict(slug="korean-supplier-email-template.html", cta="kit",
         title="Email Template for Contacting Korean Skincare Suppliers (English + Korean)",
         desc="Free bilingual English–Korean email template for your first message to a Korean skincare brand or wholesaler, plus tips on getting a reply.",
         h1="Email template: first message to a Korean skincare supplier",
         lead="Korean export teams answer faster when the question is short, numbered and in both languages. Copy this template, fill in the [brackets] and send English first with Korean underneath.",
         body="""<h2>English</h2><pre class="tpl">Subject: Wholesale inquiry from [Your Company] ([Your Country])

Dear [Supplier name] team,

My name is [Your name], and I run [Your Company], an online beauty retailer based in [Your Country]. We sell on [Amazon / Etsy / TikTok Shop / our own website] and focus on Korean skincare.

We are interested in carrying [Product name(s)] and would like to know whether you work with overseas resellers.

Could you please let me know:
1. Whether you supply wholesale to sellers in [Your Country]
2. Your minimum order quantity (MOQ) and wholesale price list
3. Your usual lead time and shipping options

Thank you for your time. I look forward to hearing from you.

Best regards,
[Your name]</pre>
<h2>한국어 (Korean)</h2><pre class="tpl">제목: [국가] [회사명] 도매 거래 문의드립니다

[공급사명] 담당자님께,

안녕하세요. 저는 [국가]에서 온라인 뷰티 쇼핑몰 [회사명]을 운영하고 있는 [이름]입니다. 저희는 [아마존 / 엣시 / 틱톡샵 / 자사몰]에서 한국 스킨케어 제품을 중심으로 판매하고 있습니다.

귀사의 [제품명] 취급을 검토하고 있어, 해외 판매자와도 거래하시는지 여쭙고자 연락드렸습니다.

아래 내용을 안내해 주시면 감사하겠습니다.
1. [국가] 판매자 대상 도매 공급 가능 여부
2. 최소주문수량(MOQ) 및 도매 가격표
3. 통상 납기 및 배송 방법

바쁘신 와중에 읽어 주셔서 감사합니다. 회신 기다리겠습니다.

[이름] 드림</pre>
<h2>Tips</h2>""" + li([
             "Korean business hours are 9:00–18:00 KST (UTC+9), Monday to Friday; replies slow down around Seollal and Chuseok.",
             "If a brand only sells through a distributor, ask who their distributor is for your country.",
             "Follow up after five to seven business days with a short, polite reminder.",
         ])),
    dict(slug="cosmetics-expiry-pao-guide.html", cta="tracker",
         title="Cosmetics Expiry Dates, PAO and Batch Codes: A Guide for Skincare Resellers",
         desc="How expiry dates, period-after-opening (PAO) symbols and batch codes work for skincare resellers, and how to avoid holding expired stock.",
         h1="Expiry dates, PAO and batch codes for skincare resellers",
         lead="When you resell cosmetics, stock that gets close to its expiry date is hard to sell. Here is how the dates work and how to keep on top of them.",
         body=li([
             "<b>Expiry / best-before</b> — the date until which an unopened product keeps its quality. Korean products often show a manufacture date and an expiry or use-by date.",
             "<b>PAO (period after opening)</b> — the open-jar symbol with a number such as 12M: how many months the product is good for once opened.",
             "<b>Batch / lot number</b> — identifies the production run. Record it for every delivery and every sale so a complaint or recall can be traced.",
             "<b>Remaining shelf life</b> — many retailers and marketplaces refuse stock close to expiry, and some set their own minimums. Ask suppliers for at least 12–18 months of remaining shelf life at dispatch.",
             "<b>Sell oldest first (FIFO)</b>, and act on anything under 180 days: bundle it, discount it or move it to a faster channel.",
         ])),
]

CTA_KEYS = {"planner": None, "US": "US", "UK": "GB", "CA": "CA", "AU": "AU"}
