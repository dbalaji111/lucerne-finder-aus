# EO data/compute grants, international funding, competitions and awards for an Australia-based EO/ML PhD student or early-career researcher (as of 16 Dec 2026)

Method note: these notes come from about 20 web searches. Direct fetches of eo4society.esa.int, planet.com and grss-ieee.org failed because those hosts are not allowed in this session's network settings, so most facts come from search-engine summaries of official pages. Each item is labelled: **[official]** = a summary of the program's own page; **[secondary]** = a news site or aggregator. Nothing here was read in full from the source page, so check each deadline at the URL before relying on it.

## 1. Data and compute grants

### Takeaway
The most useful free resources for Sentinel-2 + ML work open to an Australian PhD student are: the Google Earth Engine noncommercial Contributor tier (1,000 EECU-hours a month, free) and Partner tier; NCMAS allocations on NCI Gadi and Pawsey Setonix; AWS Cloud Credit for Research (up to US$5k for students, rolling); NVIDIA Academic Grant (faculty applicants only, so the supervisor must apply); Planet Education & Research; and Capella and Umbra open SAR data. ESA NoR is mostly tied to ESA projects and is uncertain for non-Europeans. NICFI and the Planetary Computer Hub have ended.

### Cited findings
- **Google Earth Engine noncommercial tiers (from 27 Apr 2026)** [official]
  - Community tier: 150 EECU-hours a month.
  - Contributor tier: 1,000 EECU-hours a month, "intended for graduate students, nonprofits, and scientific researchers". It needs an active billing account but noncommercial use is not charged.
  - Partner tier: for university, nonprofit or government groups doing high-impact sustainability work. It needs an application, decisions take "several business weeks", and the quota size was not stated.
  - Noncommercial status must be re-verified every year. Splitting work across projects to get more quota ("quota farming") is prohibited.
  - No country restriction was seen, so Australia appears eligible.
  - Source: [GEE noncommercial tiers](https://developers.google.com/earth-engine/guides/noncommercial_tiers)
- **AWS Cloud Credit for Research** [official]
  - Open to graduate, postgraduate and PhD students at accredited research institutions, up to US$5,000 for students.
  - Rolling review, typically 90–120 days.
  - Worldwide except the greater China region, so Australia is eligible.
  - Not for coursework, general lab funding or ongoing operational projects. Needs an institutional email address.
  - Source: [AWS Research Credits](https://aws.amazon.com/research-credits); [student FAQ](https://aws.amazon.com/government-education/research-and-technical-computing/cloud-credit-for-research/faqs/information-for-educators-and-students)
- **AWS Open Data**: Capella and Umbra SAR are hosted on the Registry of Open Data, free to access. [official] — [Umbra on AWS](https://registry.opendata.aws/umbra-open-data/); [Capella on AWS](https://registry.opendata.aws/capella_opendata/)
- **NVIDIA Academic Grant Program**
  - The official page says submissions are accepted worldwide, but a UK version of the page said it was not accepting applications. The pages conflict, so status is uncertain. [official] — [NVIDIA AGP](https://www.nvidia.com/en-us/industries/higher-education-research/academic-grant-program.md)
  - One posting says it is for full-time faculty only [secondary] — [Google Group post](https://groups.google.com/g/ranaresearchgroup/c/6FwTEye0Mc8)
  - Predicted quarterly deadlines are Dec 2026 and Mar 2027 [secondary; these are estimates] — [Atom Grants](https://atomgrants.com/grant/nvidia-academic-grant-program)
- **NVIDIA Graduate Fellowship 2027–28**: up to US$60,000. The deadline was 30 Oct 2026, so it is closed for this cycle. [official blog] — [NVIDIA blog](https://blogs.nvidia.com/blog/applications-open-graduate-fellowship-awards-2026)
- **NCMAS (NCI Gadi, Pawsey Setonix and others)**: Australia's merit allocation scheme for national supercomputers. [official wiki]
  - The 2026 round opened 8 Oct 2025, closed 31 Oct 2025, with committee meetings 11–12 Dec 2025.
  - No 2027-round dates were found. The usual October call would mean the 2027 round has already closed and 2028 opens around Oct 2027 (inference).
  - Applications go through ncmas.nci.org.au.
  - Source: [Pawsey NCMAS wiki](https://pawsey.atlassian.net/wiki/spaces/US/pages/51931324/NCMAS)
- **Pawsey Partner Merit Allocation Scheme** (for researchers at Pawsey partner institutions in WA): the page says it opens again Aug 2027. [official, possibly stale] — [Pawsey Partner scheme](https://pawsey.atlassian.net/wiki/spaces/US/pages/51931328)
- **Planet Education & Research (E&R)**: aimed at students, researchers and professors at accredited universities, with a three-tier structure introduced in Jan 2023. No current 2026 terms or quotas were found. [secondary press release] — [BusinessWire 2023](https://www.businesswire.com/news/home/20230104005416/en)
- **Planet NICFI tropical basemaps**
  - Ended: tropical mosaics left the NICFI program on 24 Jan 2025, and GFW removed Planet imagery from 1 Apr 2025. [official community post / secondary] — [Planet community](https://community.planet.com/tropical-basemaps-85/nicfi-satellite-data-program-prolongs-public-access-to-high-resolution-rainforest-satellite-images-6020); [GFW blog](https://www.globalforestwatch.org/blog/data-and-tools/planet-imagery-changes-gfw)
  - Successor is the Tropical Forest Observatory, for noncommercial tropical-forest work. It is not relevant to Australian pasture/crop work. [official] — [Planet Pulse](https://www.planet.com/pulse/tropical-forest-observatory-for-reducing-and-reversing-tropical-deforestation/)
- **Capella Open Data**
  - Free under CC BY 4.0, through the Console, Gallery or AWS S3 (no AWS account needed). [official]
  - A "Data Grant" tier gives expanded access in return for a formal research proposal.
  - Source: [Capella support](https://support.capellaspace.com/what-is-the-capella-open-data-program)
- **Umbra Open Data Program**
  - 20+ time-series sites at 25 cm–1 m resolution, no sign-up, more than US$4M of data released. [official] — [Umbra blog](https://umbra.space/blog/umbra-releases-over-4-million-in-free-sar-data/)
  - A NASA CSDA evaluation (2026) flagged geolocation, metadata and documentation issues. [official] — [NASA CSDA Umbra evaluation](https://science.nasa.gov/wp-content/uploads/2026/06/umbra-pi-evaluation-summary-signed.pdf)
- **Microsoft Planetary Computer**
  - The free Hub (compute) was retired on 6 Jun 2024. [official GitHub] — [PC discussion #347](https://github.com/microsoft/PlanetaryComputer/discussions/347)
  - The data catalog/STAC is still free to use, and HLS was added in Oct 2025. [official] — [NASA Earthdata](https://www.earthdata.nasa.gov/news/blog/harmonized-landsat-sentinel-2-hls-data-now-available-microsofts-planetary-computer)
  - Planetary Computer Pro (preview from May 2025) is a paid enterprise product, not a grant. — [Azure blog](https://azure.microsoft.com/en-us/blog/microsoft-planetary-computer-pro-unlocking-ai-powered-geospatial-insights-for-enterprises-across-industries/)
- **ESA Network of Resources (NoR) sponsorship**
  - Vouchers go to users "involved in ESA projects" for non-revenue research, pre-commercial or development work with EO data. [official snippet] — [ESA EO4Society sponsorship](https://eo4society.esa.int/sponsorship)
  - Vouchers are worth up to €5,000. [secondary: UP42 docs] — [UP42 NoR](https://docs.up42.com/getting-started/network-of-resources)
  - Without an ESA project, EODC limits sponsorship to the Sentinel-1 datacube, €5k and one year. [official provider doc] — [EODC](https://docs.eodc.eu/_sources/EODC_DataCatalogue/Funding_options/EODC_sponsoring.md.txt)
  - An aggregator lists its scope as "Europe, Norway, Switzerland, UK and Canada". [secondary] — [Scientify](https://www.scientifyresearch.org/grant/nor-sponsorship-esa-call-earth-observation/)

### Inferences
- For a Sentinel-2 time-series ML PhD in Australia, the highest-value, lowest-effort steps are:
  - GEE Contributor tier, or a Partner-tier application if heavier compute is needed.
  - AWS student credits (US$5k).
  - NCMAS or institutional HPC through the supervisor.
  - NVIDIA AGP, which the supervisor would have to lead because it is faculty-only.
- ESA NoR is uncertain or unlikely for an Australia-only applicant without an ESA project. Email NoR-Sponsorship-Requests@esa.int to check.

### Gaps
- No current details for: Planet E&R tiers and quotas; Maxar/Vantor research access; Airbus OneAtlas research; Satellogic; Google.org; Microsoft AI for Good grants.
- Not covered by searches: Copernicus Data Space Ecosystem quotas (free, but tiers were not verified); ARDC Nectar; NCI start-up / Flagship schemes.
- NCMAS 2027 round dates were not confirmed.

## 2. International research funding open to Australians

### Takeaway
Most ESA and NASA research funding cannot go to Australian institutions:
- ESA fellowships need ESA member/participating-state nationality.
- NASA ROSES allows foreign proposers only on a no-exchange-of-funds basis.

Realistic international money comes from IEEE GRSS (Student Grand Challenge seed funding, travel grants), ISPRS Foundation travel grants (next major round tied to the 2030 Congress, plus mid-term symposia) and GRSS IDEA microgrants.

### Cited findings
- **ESA Living Planet Fellowship**: candidates must hold nationality of an ESA Member or Associated State participating in FutureEO-1 Block 4 (2023 rules). The 2025 call was for "young researchers in ESA Member States". Not open to Australians unless they hold an eligible European/Canadian nationality. [official FAQ snippet] — [ESA LPF FAQ](https://eo4society.esa.int/?p=23298); [LPF 2025 call](https://eo4society.esa.int/?p=29168)
- **ESA Research Fellowship (postdoc)**: limited to citizens of ESA Member, Associated or Cooperating States (incl. Canada). Not open to Australians. [official] — [ESA careers](https://www.esa.int/About_Us/Careers_at_ESA/Post_Docs_Research_Fellowship)
- **NASA ROSES**
  - Foreign organisations may propose, but "all research at non-U.S. organizations will be conducted on the basis of no exchange of funds". [official grants.gov]
  - ROSES-27 is due by January 2027.
  - Australians can only join as unfunded collaborators on US-led proposals.
  - Source: [grants.gov ROSES](https://simpler.grants.gov/opportunity/359989)
- **NASA EarthRISE Developers Academy**: 2026 guidelines exist. Foreign eligibility was not checked. — [NASA guidelines PDF](https://appliedsciences.nasa.gov/sites/default/files/2026-02/NASA%20EarthRISE%20Developers%20Academy%20Application%20Guidelines_Jan26_0.pdf)
- **IEEE GRSS 6th Student Grand Challenge**
  - Topic: a 1P PocketQube to monitor RFI in microwave radiometry bands.
  - Funding: up to US$10,000 seed funding per team, plus up to US$2,000 travel for one presenter to IGARSS 2027, subject to approval and available funds.
  - The deadline was not retrieved. Past calls were due in mid-December (5th: before 13 Dec 2024), so it may be closing now or already closed.
  - The topic is hardware/RFI, so it is a poor fit for Sentinel-2 ML.
  - Source [official snippet]: [GRSS SGC6 call](https://www.grss-ieee.org/groups-initiatives/call-for-proposals-6th-ieee-grss-student-grand-challenge-sgc/)
- **IGARSS 2027** is in Reykjavik, Iceland. [official GRSS report] — [DLR eLib PDF](https://elib.dlr.de/206810/1/GRSS_Awards_Presented_at_the_IGARSS_2024_Banquet_Conference_Reports.pdf)
  - GRSS travel grants for IGARSS normally need an accepted paper and GRSS student membership. [secondary] — [IGARSS 2025 scholarship](https://events.vtools.ieee.org/m/493180); [UF news](https://faculty.eng.ufl.edu/machine-learning/2025/04/congratulations-to-meilun-zhou-on-receiving-an-ieee-grss-travel-grant-for-igarss-2025/)
  - The 2027 call was not found.
- **GRSS IDEA programs**: Family Cares Grant (for caregivers attending IGARSS, M2GARSS or InGARSS; claim within 30 days of travel) and Professional Development Microgrants. [official] — [Family Cares](https://www.grss-ieee.org/community/groups-initiatives/idea/family-cares-grant-program/); [Microgrants](https://www.grss-ieee.org/community/groups-initiatives/idea/professional-development-microgrants/)
- **GRSS Young Professionals funding call** exists; details were not retrieved. — [GRSS YP funding](https://www.grss-ieee.org/resources/news/call-for-ieee-grss-young-professionals-funding/)
- **ISPRS Foundation (TIF) travel grants**
  - For the Toronto Congress (4–11 Jul 2026): deadline 12 Jan 2026, 28 awards to people from 17 countries. Closed.
  - Preference for postgraduates and early-career researchers with an accepted paper. Undergraduates are not eligible.
  - TIF also funds mid-term symposia, so watch for 2027–28 symposium calls.
  - Source [official]: [TIF announcements](https://www.isprs.org/foundation/announcements/default.aspx); [GEC guidelines PDF](https://www.isprs.org/foundation/PDF/251106-GEC_travel_grants_guidelines.pdf)
- **ISPRS C.P. Lo Travel Grant**: HK$25,000 plus certificate. Timing was not confirmed. [official] — [ISPRS C.P. Lo](https://isprs.org/society/awards/lo.aspx)
- **ESA GDA "Impact Stories from Space" Challenge 2026**: submissions closed 1 Nov 2026. [official] — [ESA GDA](https://gda.esa.int/?p=8494)

### Inferences
- An Australian PhD student cannot lead or be funded by ESA fellowships or NASA ROSES. Collaborating with US or EU groups (unfunded) is the main route.
- GRSS membership (cheap for students) unlocks several small grants and IGARSS travel funding. Targeting an IGARSS 2027 paper is the most practical route to international travel money.

### Gaps
- Not covered by searches: JAXA (e.g. EORC research announcements); ISRO; UK Space Agency International Bilateral Fund; GEO/CEOS; APRSAF; UN-SPIDER; World Bank/FAO Hand-in-Hand; EGU/AGU student travel. None were verified, so do not assert eligibility for them.
- IGARSS 2027 travel grant deadlines and the SGC6 deadline were not retrieved because grss-ieee.org was blocked in this session.

## 3. Competitions, prizes and awards (Australian and international)

### Takeaway
Live now:
- **Australian Space Awards 2027**: nominations close 12 Feb 2027. Includes an Academic of the Year category and an "Earth Observation Program of the Year".

Yearly cycles to plan for:
- L'Oréal-UNESCO For Women in Science ANZ Fellowships: A$25k, ECR women/non-binary within 5 years post-PhD, opens late January.
- Geospatial Council of Australia Geospatial Excellence Awards (formerly APSEA): has student categories.
- Copernicus Masters / CASSINI Challenges: Europe-focused, €100k prizes.

### Cited findings
- **Australian Space Awards 2027 (Space Connect / Momentum Media)** — OPEN
  - Nominations close Fri 12 Feb 2027; finalists 11 Mar 2027; gala Thu 6 May 2027 at Luna Park, Sydney.
  - 30+ categories, e.g. Academic of the Year, Scientist of the Year, Innovator of the Year, Earth Observation Program of the Year.
  - Source [official / secondary]: [Space Connect awards](https://www.spaceconnectonline.com.au/ausspaceawards); [Defence Connect](https://www.defenceconnect.com.au/joint-capabilities/19091-nominations-open-for-prestigious-australasian-space-awards-2027)
- **Geospatial Council of Australia – Geospatial Excellence Awards** (renamed from APSEA)
  - Past rounds had Undergraduate and Postgraduate Student awards. Individual awards are open to anyone in the field (members only for Professional and Future Leader awards), with no entry fee.
  - Activities must fall within the 18 months before nomination.
  - The 2025 awards were presented at Locate25. 2027 timing was not found; usually announced at the Locate conference.
  - Source [official / secondary]: [GCA awards](https://geospatialcouncil.org.au/geospatial-excellence-awards/); [APSEA archive](https://geospatialcouncil.org.au/?p=209393); [Spatial Source 2024](https://www.spatialsource.com.au/entries-open-for-2024-geospatial-excellence-awards)
- **L'Oréal-UNESCO For Women in Science ANZ Fellowships** [official guide]
  - Five fellowships of A$25,000 each (four Australia, one NZ).
  - Eligibility: female or non-binary, living in Australia or NZ, five years or less post-PhD. Suits a post-PhD ECR, not a current PhD student.
  - Applications open late January each year (2025 round: 24 Jan–5 Mar).
  - 2027 dates not yet published; expect about late Jan–early Mar 2027.
  - Source: [FWIS FAQ](https://www.forwomeninscience.com.au/faq); [2026 guide](https://www.forwomeninscience.com.au/ForWomen_in_Science-2026Fellowships-Guide_for_Applicants.pdf)
- **Copernicus Masters / CASSINI Challenges (EU)**
  - The 2026 edition offered €100,000 per winner. [official EUSPA] — [CASSINI 2026](https://euspa.europa.eu/newsroom-events/news/cassini-challenges-competition-back)
  - Winners in 2026 were EU companies. [official] — [CASSINI winners 2026](https://www.euspa.europa.eu/cassini-challenges-winners-2026)
  - Non-EU eligibility was not confirmed; CASSINI is generally aimed at EU entities (inference).
  - Copernicus Masters (run by AZO) 2026 details were not found.
- **SmartSat CRC Dr Peter Woodgate Scholarships for Earth Observation**
  - A$35,000 a year top-up for Masters by Research or PhD students in EO, awarded each year 2024–2026.
  - 2026 is the last scheduled round, and the 2027 status is unknown.
  - Source [official]: [SmartSat](https://smartsatcrc.com/education/study-with-us/dr-peter-woodgate-scholarships-for-earth-observation/)
- **Australian Academy of Science 2027 awards and funding** opened in 2026 (details not retrieved). [official] — [AAS news](https://www.science.org.au/news-events/news-views/2027-award-funding-opportunities-now-open)
- **Andy Thomas Space Foundation scholarships**: exist, listed by UniSA; not detailed here. — [UniSA](https://i.unisa.edu.au/students/scholarships/external-scholarships/the-andy-thomas-space-foundation-scholarships)

### Inferences
- The best immediate actions:
  - Australian Space Awards 2027 (Academic of the Year, or an EO-related category if the work has impact), deadline 12 Feb 2027.
  - Prepare for L'Oréal-UNESCO (post-PhD) and the GCA Excellence Awards Postgraduate Student category.
- European competitions such as CASSINI and Copernicus Masters are of limited use without an EU partner.

### Gaps
- Not verified: ActInSpace; NASA Space Apps (Australia; usually October, so 2026 is done); SSSI legacy awards; EOA student awards (none found); Women in Spatial; ATSE Elevate (believed closed to new intakes, not verified).
- Industry scholarships from Fleet Space, Gilmour, Spiral Blue, Esri Australia, Cibo Labs and FrontierSI: none found in searches, so no dedicated programs can be confirmed.
