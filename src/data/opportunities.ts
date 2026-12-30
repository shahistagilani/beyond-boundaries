export const LAST_CATALOGUE_CHECK = '2026-12-29'

export const categories = [
  'exchange',
  'scholarship',
  'grant',
  'fellowship',
  'conference',
  'mun',
  'internship',
  'externship',
] as const

export const levels = ['school', 'undergrad', 'postgrad'] as const
export const locations = ['india', 'abroad', 'online'] as const
export const costs = ['fully-funded', 'partial', 'paid'] as const

export type Category = (typeof categories)[number]
export type Level = (typeof levels)[number]
export type Location = (typeof locations)[number]
export type Cost = (typeof costs)[number]

export type Opportunity = {
  id: string
  title: string
  organiser: string
  category: Category
  levels: Level[]
  locations: Location[]
  cost: Cost
  eligibility: string
  funding: string
  /** ISO date when an official source confirmed a current deadline. Null means check the official site. */
  deadline: string | null
  deadlineNote: string
  officialUrl: string
  summary: string
  lastVerified: string
}

export const categoryLabels: Record<Category, string> = {
  exchange: 'Student exchange',
  scholarship: 'Scholarship',
  grant: 'Grant',
  fellowship: 'Fellowship',
  conference: 'Conference',
  mun: 'Model UN',
  internship: 'Internship',
  externship: 'Externship',
}

export const levelLabels: Record<Level, string> = {
  school: 'School',
  undergrad: 'Undergraduate',
  postgrad: 'Postgraduate',
}

export const locationLabels: Record<Location, string> = {
  india: 'India',
  abroad: 'Abroad',
  online: 'Online',
}

export const costLabels: Record<Cost, string> = {
  'fully-funded': 'Fully funded',
  partial: 'Partial funding',
  paid: 'Self-funded or unpaid',
}

const verified = LAST_CATALOGUE_CHECK

export const opportunities: Opportunity[] = [
  {
    id: 'csss',
    title: 'PM-USP Central Sector Scheme of Scholarship',
    organiser: 'Department of Higher Education, Ministry of Education',
    category: 'scholarship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Above the 80th percentile in Class 12, regular college study in India, and family income up to Rs 4.5 lakh a year.',
    funding:
      'Rs 12,000 a year for the first three years of college, and Rs 20,000 a year at postgraduate level or in the later years of technical courses.',
    deadline: '2026-12-31',
    deadlineNote: 'Fresh applications for this cycle close on 31 December 2026 on the National Scholarship Portal.',
    officialUrl: 'https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf',
    summary:
      'A merit-cum-means scholarship for college and university students in India. Apply through the National Scholarship Portal.',
    lastVerified: verified,
  },
  {
    id: 'nmmss',
    title: 'National Means-cum-Merit Scholarship',
    organiser: 'Department of School Education and Literacy',
    category: 'scholarship',
    levels: ['school'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Students entering Class 9 in government, government-aided or local-body schools, with parental income up to Rs 3.5 lakh. Kendriya Vidyalayas, Navodaya schools and private schools are not covered.',
    funding: 'Rs 12,000 a year, from Class 9 through Class 12 if renewal conditions are met.',
    deadline: '2026-12-31',
    deadlineNote:
      'The National Scholarship Portal listed student applications as open until 31 December 2026. State selection tests are separate.',
    officialUrl:
      'https://www.dsel-education.gov.in/offerings/schemes-and-services/details/national-means-cum-merit-scholarship-scheme-IzNyYTMtQWa',
    summary:
      'A school scholarship meant to help meritorious students from lower-income families stay in school after Class 8.',
    lastVerified: verified,
  },
  {
    id: 'yasasvi-schools',
    title: 'PM YASASVI Top Class Education in Schools',
    organiser: 'Department of Social Justice and Empowerment',
    category: 'scholarship',
    levels: ['school'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'OBC, EBC and DNT students in identified top-class schools, with household income below Rs 2.5 lakh. Selection is by merit on previous-class marks. The scheme procedure lists a minimum of 60% in Class 8 or 10.',
    funding:
      'Scheme material lists Rs 75,000 a year for Classes 9 and 10, and Rs 1,25,000 a year for Classes 11 and 12, toward school or hostel fees.',
    deadline: '2026-12-31',
    deadlineNote:
      'The National Scholarship Portal listed fresh applications for this school scheme as open until 31 December 2026.',
    officialUrl: 'https://scholarships.gov.in/public/schemeGuidelines/3061_G.pdf',
    summary:
      'Support for eligible OBC, EBC and DNT students studying in identified top-class schools.',
    lastVerified: verified,
  },
  {
    id: 'inspire-she',
    title: 'INSPIRE Scholarship for Higher Education',
    organiser: 'Department of Science and Technology',
    category: 'scholarship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Students in eligible basic and natural science degrees who meet a published merit route, such as the top 1% in Class 12 or a listed national exam rank.',
    funding:
      'Rs 80,000 a year: Rs 5,000 a month plus a Rs 20,000 summer mentorship grant, for up to five years.',
    deadline: null,
    deadlineNote: 'Applications open only against a call on the INSPIRE portal. Check official site for the next call.',
    officialUrl: 'https://www.online-inspire.gov.in/',
    summary:
      'A government scholarship for students who choose basic and natural sciences at bachelor’s and master’s level in India.',
    lastVerified: verified,
  },
  {
    id: 'reliance-ug',
    title: 'Reliance Foundation Undergraduate Scholarships',
    organiser: 'Reliance Foundation',
    category: 'scholarship',
    levels: ['undergrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Indian citizens resident in India, Class 12 with at least 60%, enrolled in the first year of a regular full-time degree, with household income under Rs 15 lakh.',
    funding: 'Up to Rs 2 lakh over the degree, awarded on merit-cum-means.',
    deadline: null,
    deadlineNote: 'The 2026-27 window is closed. Check official site for the next cycle.',
    officialUrl: 'https://scholarships.reliancefoundation.org/',
    summary:
      'A large undergraduate scholarship for first-year students in any stream at colleges in India.',
    lastVerified: verified,
  },
  {
    id: 'reliance-pg',
    title: 'Reliance Foundation Postgraduate Scholarships',
    organiser: 'Reliance Foundation',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'First-year postgraduate students in listed engineering, computing, energy and life-science programmes, with the published GATE or CGPA bar.',
    funding: 'Up to Rs 6 lakh over the degree, plus scholar-community activities.',
    deadline: null,
    deadlineNote: 'The 2026-27 window is closed. Check official site for the next cycle.',
    officialUrl: 'https://www.scholarships.reliancefoundation.org/PG_Scholarship',
    summary:
      'Merit scholarships for first-year postgraduate students in selected science and engineering fields in India.',
    lastVerified: verified,
  },
  {
    id: 'aditya-birla',
    title: 'Aditya Birla Scholarships',
    organiser: 'Aditya Birla Group',
    category: 'scholarship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Top 20 students, by entrance rank at admission, at listed IIMs, XLRI, IITs, BITS Pilani campuses and named national law universities. Students apply through the dean.',
    funding:
      'Listed amounts: Rs 3,00,000 a year at IIMs and XLRI, Rs 1,50,000 a year at IITs and BITS Pilani, and Rs 1,80,000 a year or actual fees, whichever is lower, for law.',
    deadline: null,
    deadlineNote: 'The dean invites eligible students. Check official site and your institute for dates.',
    officialUrl: 'https://www.adityabirlascholars.net/',
    summary:
      'Institute-nominated scholarships for high-ranking students in management, engineering and law.',
    lastVerified: verified,
  },
  {
    id: 'inlaks',
    title: 'Inlaks Scholarship',
    organiser: 'Inlaks Shivdasani Foundation',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian passport holders resident in India, born on or after 1 January 1996 for the published cycle, with a degree from a recognised Indian university and an offer from an eligible overseas course.',
    funding:
      'Covers tuition, living costs, one-way travel, visa costs and a health allowance, up to USD 120,000, depending on the course.',
    deadline: null,
    deadlineNote: 'The 2026 cycle is closed. Check official site for the next opening.',
    officialUrl: 'https://inlaksfoundation.org/opportunities/scholarship/',
    summary:
      'Postgraduate study in the UK, Europe or the United States for young Indian graduates. Some subjects are excluded.',
    lastVerified: verified,
  },
  {
    id: 'fulbright-nehru-masters',
    title: "Fulbright-Nehru Master's Fellowships",
    organiser: 'United States-India Educational Foundation',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian graduates with the published degree and marks requirement, at least three years of relevant full-time work, and leadership or community experience. Listed fields only.',
    funding:
      'J-1 visa support, round-trip travel, tuition and fees, living costs, and accident and sickness cover. Dependents are not funded.',
    deadline: null,
    deadlineNote:
      'The last published Master’s deadline was 14 May 2025. No later Master’s call was confirmed. Check official site.',
    officialUrl:
      'https://usief.org.in/fulbright-fellowships/fellowships-for-indian-citizen/fulbright-nehru-masters-fellowships/',
    summary:
      'Up to two years of master’s study in the United States for Indian citizens who plan to return and contribute in India.',
    lastVerified: verified,
  },
  {
    id: 'chevening-india',
    title: 'Chevening Scholarships for India',
    organiser: 'UK government, Chevening',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Citizens of an eligible country, with an undergraduate degree that qualifies for a UK master’s, at least 2,800 hours of work experience, and a commitment to return home for two years.',
    funding: 'A fully funded UK master’s scholarship. Confirm the current award terms on the official page.',
    deadline: null,
    deadlineNote: 'Applications for 2027-28 are closed. Check official site for the next window.',
    officialUrl: 'https://www.chevening.org/scholarship/india/',
    summary:
      'The UK government’s international scholarship for a one-year master’s degree, open to applicants from India.',
    lastVerified: verified,
  },
  {
    id: 'rhodes-india',
    title: 'Rhodes Scholarship for India',
    organiser: 'Rhodes Trust',
    category: 'scholarship',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian citizens with an Indian passport, with the published study-in-India and age rules for the India constituency, and academic results that meet Oxford’s entry bar.',
    funding: 'A fully funded postgraduate scholarship at the University of Oxford. Confirm tenure details on the official page.',
    deadline: null,
    deadlineNote:
      'The 2027 India cycle closed on 23 July 2026. Check official site for the next opening.',
    officialUrl: 'https://www.rhodeshouse.ox.ac.uk/scholarships/applications/india/',
    summary:
      'Five Rhodes Scholarships are offered through the India constituency for postgraduate study at Oxford.',
    lastVerified: verified,
  },
  {
    id: 'commonwealth-masters-india',
    title: 'Commonwealth Master’s Scholarship',
    organiser: 'Commonwealth Scholarship Commission in the UK',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian citizens permanently resident in India, usually with at least 60% in graduation, applying for a one-year taught master’s. MBA degrees are not funded. Candidates must show they cannot otherwise afford UK study.',
    funding: 'A fully funded Commonwealth Master’s award in the UK. Confirm the current package on the official page.',
    deadline: null,
    deadlineNote:
      'The 2027 nomination windows have closed. Indian candidates apply through the CSC portal and the Ministry of Education. Check official site.',
    officialUrl: 'https://cscuk.fcdo.gov.uk/apply/',
    summary:
      'UK master’s scholarships for students from Commonwealth countries, including India, nominated through the Ministry of Education.',
    lastVerified: verified,
  },
  {
    id: 'erasmus-mundus',
    title: 'Erasmus Mundus Joint Masters',
    organiser: 'European Union, Erasmus+',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Applicants with a bachelor’s degree, or in the final year, who graduate before the master’s starts. Students apply to each programme, not to a single central portal.',
    funding:
      'Many programmes offer full scholarships covering participation costs and contributing to travel, visa and living costs. Not every listed master’s offers a scholarship.',
    deadline: null,
    deadlineNote:
      'Most programmes take applications between October and January. Each master’s sets its own date. Check official site.',
    officialUrl: 'https://www.eacea.ec.europa.eu/scholarships/erasmus-mundus-catalogue_en',
    summary:
      'Joint master’s degrees taught across several countries, with scholarships available on many programmes.',
    lastVerified: verified,
  },
  {
    id: 'gates-cambridge',
    title: 'Gates Cambridge Scholarship',
    organiser: 'Gates Cambridge Trust, University of Cambridge',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Citizens of any country outside the UK applying for an eligible full-time postgraduate course at Cambridge, including many one-year master’s courses and PhDs.',
    funding: 'A full-cost Cambridge postgraduate scholarship. Confirm the current award on the official page.',
    deadline: null,
    deadlineNote:
      'Deadlines depend on the course, usually in December or January. Check official site.',
    officialUrl: 'https://www.gatescambridge.org/apply/',
    summary:
      'Postgraduate funding at Cambridge for outstanding students from outside the UK, including applicants from India.',
    lastVerified: verified,
  },
  {
    id: 'clarendon',
    title: 'Clarendon Fund scholarships',
    organiser: 'University of Oxford',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Applicants to a new Oxford master’s or DPhil who apply by the December or January deadline for that course. No nationality restriction.',
    funding:
      'Course fees in full, plus a living-expenses grant. The published full-time grant for 2025-26 was at least £20,780.',
    deadline: null,
    deadlineNote: 'You are considered automatically if you meet the course deadline. Check official site.',
    officialUrl: 'https://www.ox.ac.uk/admissions/graduate/fees-and-funding/funding/clarendon',
    summary:
      'Oxford’s main graduate scholarship scheme. There is no separate Clarendon application form.',
    lastVerified: verified,
  },
  {
    id: 'daad-helmut-schmidt',
    title: 'DAAD Helmut-Schmidt Programme',
    organiser: 'German Academic Exchange Service',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Graduates from developing and emerging countries, including India, with a strong first degree in social sciences, law, economics, public policy or administration, and relevant practical experience.',
    funding:
      'The 2027 announcement lists a scholarship of €992 a month, health insurance, travel allowances, a study grant, and a German language course. Tuition is waived.',
    deadline: null,
    deadlineNote: 'The 2027 application window has closed. Check official site for the next call.',
    officialUrl:
      'https://www.daad.de/en/studying-in-germany/scholarships/daad-funding-programmes/helmut-schmidt-programme/',
    summary:
      'Master’s scholarships in Germany for public policy and good governance, taught in English.',
    lastVerified: verified,
  },
  {
    id: 'mext-india',
    title: 'Japanese Government (MEXT) Scholarships',
    organiser: 'Embassy of Japan in India',
    category: 'scholarship',
    levels: ['school', 'undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian applicants who meet the age, marks and course rules for the scholarship type they choose, such as undergraduate, research, or specialised training.',
    funding:
      'Published undergraduate terms include a monthly allowance, exempted education fees and round-trip airfare. Amounts differ by scholarship type.',
    deadline: null,
    deadlineNote:
      'Most 2027 windows listed by the Embassy are closed. Check official site for any type still open.',
    officialUrl: 'https://www.in.emb-japan.go.jp/education/japanese_government_scholarships.html',
    summary:
      'Japanese government scholarships administered for India by the Embassy of Japan. No application fee is charged.',
    lastVerified: verified,
  },
  {
    id: 'charpak-masters',
    title: 'France Excellence Charpak Master Scholarship',
    organiser: 'Embassy of France in India, Campus France India',
    category: 'scholarship',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'partial',
    eligibility:
      'Indian citizens or OCI card holders aged 30 or under, enrolled or graduated from an Indian institution, applying to a full-time master’s in France.',
    funding:
      'Monthly living allowance of €860, visa and Campus France fee waivers, health cover, and housing assistance. Travel is not covered.',
    deadline: null,
    deadlineNote: 'Check official site for the current application window.',
    officialUrl: 'https://www.inde.campusfrance.org/charpak-master-s-scholarship',
    summary:
      'French government support for Indian students pursuing a master’s degree in France.',
    lastVerified: verified,
  },
  {
    id: 'jn-tata',
    title: 'J. N. Tata Endowment loan scholarship',
    organiser: 'J. N. Tata Endowment',
    category: 'grant',
    levels: ['postgrad'],
    locations: ['abroad'],
    cost: 'partial',
    eligibility:
      'Indian citizens, graduates of a recognised Indian university with at least 60%, planning full-time postgraduate, PhD or postdoctoral study overseas.',
    funding:
      'A merit loan scholarship of up to Rs 20 lakh, at 2% simple interest, repayable from the third to the seventh year. This is repayable support, not a gift.',
    deadline: null,
    deadlineNote: 'The published 2026 window has closed. Check official site for the next cycle.',
    officialUrl: 'https://jntataendowment.org/',
    summary:
      'Long-running loan scholarships for Indian students going abroad for higher study.',
    lastVerified: verified,
  },
  {
    id: 'narotam-sekhsaria',
    title: 'Narotam Sekhsaria Foundation PG Scholarship',
    organiser: 'Narotam Sekhsaria Foundation',
    category: 'grant',
    levels: ['postgrad'],
    locations: ['india', 'abroad'],
    cost: 'partial',
    eligibility:
      'Indian nationals resident in India, under 30 as of 31 January 2027, who have graduated from an accredited Indian university or are in the final year.',
    funding:
      'Repayable, interest-free assistance toward tuition, in full or in part. There is no fixed minimum or maximum. A Rs 500 registration fee applies.',
    deadline: '2027-03-15',
    deadlineNote: 'Applications for 2027-28 open on 4 January 2027 and close on 15 March 2027.',
    officialUrl: 'https://pg.nsfoundation.co.in/',
    summary:
      'Merit-based postgraduate support for study in India or abroad, with mentoring. The award is repayable.',
    lastVerified: verified,
  },
  {
    id: 'aga-khan-isp',
    title: 'Aga Khan Foundation International Scholarship',
    organiser: 'Aga Khan Foundation',
    category: 'grant',
    levels: ['postgrad'],
    locations: ['india', 'abroad'],
    cost: 'partial',
    eligibility:
      'Outstanding students from listed countries, including India, with a bachelor’s degree, genuine financial need, and admission to the first year of a postgraduate programme. Preference is given to applicants under 30.',
    funding:
      'Half grant and half loan, covering tuition and living expenses. International travel is not covered. Study in the UK is not supported.',
    deadline: null,
    deadlineNote: 'The 2026-27 cycle is closed. The next cycle is expected in early 2027. Check official site.',
    officialUrl: 'https://the.akdn/en/what-we-do/developing-human-capacity/education/international-scholarships',
    summary:
      'Need-based postgraduate funding for students from selected countries, including India.',
    lastVerified: verified,
  },
  {
    id: 'afs-india',
    title: 'AFS Intercultural Programs India',
    organiser: 'AFS Intercultural Programs India',
    category: 'exchange',
    levels: ['school'],
    locations: ['abroad'],
    cost: 'paid',
    eligibility:
      'School students in India who meet the age and programme rules for the destination they choose. Selection includes an application and interview.',
    funding:
      'Most sending programmes are paid by the family. Published programme pages list fees that vary by country and length. Some scholarship routes exist separately, such as YES.',
    deadline: null,
    deadlineNote: 'Dates and fees differ by programme. Check official site.',
    officialUrl: 'https://india.afs.org/study-abroad/',
    summary:
      'Short and school-year exchanges for Indian students, living with a host family and attending school abroad.',
    lastVerified: verified,
  },
  {
    id: 'yes-india',
    title: 'Kennedy-Lugar YES programme, India',
    organiser: 'U.S. Department of State, with AFS India',
    category: 'exchange',
    levels: ['school'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian citizens resident in India, in Classes 8 to 11, with the published birth-date range, a B average, and intermediate English. Students who have finished secondary school are not eligible.',
    funding:
      'Round-trip airfare, pre-departure orientation, host-family placement, a modest monthly stipend, health insurance, and programme activities. Passport and medical costs are not covered.',
    deadline: null,
    deadlineNote: 'The current India application round is closed. Check official site for the next cycle.',
    officialUrl: 'https://www.yesprograms.org/countries/india',
    summary:
      'A fully funded semester in a U.S. high school for selected Indian secondary students.',
    lastVerified: verified,
  },
  {
    id: 'rotary-youth-exchange',
    title: 'Rotary Youth Exchange',
    organiser: 'Rotary International and local Rotary districts',
    category: 'exchange',
    levels: ['school'],
    locations: ['abroad'],
    cost: 'partial',
    eligibility:
      'Students aged 15 to 19. In India, a local Rotary club sponsors the application. Districts set their own process.',
    funding:
      'Room, board and school fees are provided. Students usually pay airfare, insurance, travel documents and spending money.',
    deadline: null,
    deadlineNote: 'Each district sets its own deadline. Contact a local Rotary club and check official site.',
    officialUrl: 'https://www.rotary.org/get-involved/youth-programs/rotary-youth-exchange',
    summary:
      'A school-year or short exchange abroad, arranged through Rotary clubs rather than a single national portal.',
    lastVerified: verified,
  },
  {
    id: 'charpak-exchange',
    title: 'France Excellence Charpak Exchange',
    organiser: 'Campus France India',
    category: 'exchange',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'partial',
    eligibility:
      'Indian nationals or OCI card holders aged 30 or under, enrolled in an Indian institution that has a partnership with the French host, and nominated by the home institution.',
    funding:
      'Monthly stipend of €860, social security, and visa and Campus France fee waivers.',
    deadline: null,
    deadlineNote:
      'Campus France said the Spring 2027 call will not open. Check official site for the next session.',
    officialUrl: 'https://www.inde.campusfrance.org/france-excellence-charpak-scholarship-program',
    summary:
      'A funded semester in France for Indian bachelor’s or master’s students on an institutional exchange.',
    lastVerified: verified,
  },
  {
    id: 'mitacs-globalink',
    title: 'Mitacs Globalink Research Internship',
    organiser: 'Mitacs, with AICTE for the India cohort',
    category: 'fellowship',
    levels: ['undergrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Indian nationals in a full-time undergraduate programme at an institution on the published India list. For the 2027 cohort, IIT students were not eligible. Grade and year rules apply.',
    funding:
      'Support toward airfare, local transport, housing, enrolment fees, food and incidentals, plus emergency health insurance.',
    deadline: null,
    deadlineNote: 'The Summer 2027 student call has concluded. Check official site for the next call.',
    officialUrl: 'https://www.mitacs.ca/our-programs/globalink-research-internship-students/',
    summary:
      'A 12-week research internship at a Canadian university for eligible undergraduates from partner countries, including India.',
    lastVerified: verified,
  },
  {
    id: 'charpak-summer',
    title: 'France Excellence Charpak Summer Training',
    organiser: 'Campus France India',
    category: 'fellowship',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'partial',
    eligibility:
      'Indian nationals resident in India, aged 30 or under, enrolled in an Indian bachelor’s or master’s programme, with an invitation from a French laboratory or institution.',
    funding:
      '€700 a month for up to two months, plus visa and Campus France fee waivers. Travel, insurance and housing are not covered.',
    deadline: null,
    deadlineNote: 'Check official site for the current call.',
    officialUrl: 'https://www.inde.campusfrance.org/france-excellence-charpak-summer-training-scholarship',
    summary:
      'A short research internship or project in France during the academic break, for Indian university students.',
    lastVerified: verified,
  },
  {
    id: 'teach-for-india',
    title: 'Teach For India Fellowship',
    organiser: 'Teach For India',
    category: 'fellowship',
    levels: ['postgrad'],
    locations: ['india'],
    cost: 'fully-funded',
    eligibility:
      'Indian citizens or OCI card holders who will have completed graduation by June or July 2027, applying for the first time in this cycle. Teaching experience is not required.',
    funding:
      'A two-year teaching fellowship with a monthly salary. The fellowship page lists Rs 30,000 a month, subject to change, plus a relocation allowance.',
    deadline: '2027-02-07',
    deadlineNote: 'The official application page lists 11:59 PM IST on 7 February 2027.',
    officialUrl: 'https://apply.teachforindia.org/',
    summary:
      'A two-year classroom fellowship in Indian cities for graduates who want to work on educational equity.',
    lastVerified: verified,
  },
  {
    id: 'lamp',
    title: 'LAMP Fellowship',
    organiser: 'PRS Legislative Research',
    category: 'fellowship',
    levels: ['postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Indian citizens born on or after 1 June 2001 for the 2027-28 batch, with a bachelor’s degree completed before the fellowship begins. OCI card holders are not eligible.',
    funding: 'A stipend of Rs 23,000 a month during the fellowship in New Delhi.',
    deadline: null,
    deadlineNote: 'Applications for 2027-28 are closed. Check official site for the next cycle.',
    officialUrl: 'https://prsindia.org/lamp',
    summary:
      'A year working with a Member of Parliament, with training from PRS Legislative Research.',
    lastVerified: verified,
  },
  {
    id: 'young-india-fellowship',
    title: 'Young India Fellowship',
    organiser: 'Ashoka University',
    category: 'fellowship',
    levels: ['postgrad'],
    locations: ['india'],
    cost: 'fully-funded',
    eligibility:
      'Applicants who have completed, or will complete by summer 2027, a recognised undergraduate degree. There is no age limit.',
    funding:
      'Ashoka describes the residential fellowship as entirely on scholarship. Need-based support is assessed after an offer. Confirm the current terms on the official page.',
    deadline: '2027-01-10',
    deadlineNote:
      'Round 1 closes on 10 January 2027. Round 2, the final deadline for this cycle, is 21 March 2027.',
    officialUrl: 'https://www.ashoka.edu.in/yif-admissions/',
    summary:
      'A year-long residential postgraduate diploma in interdisciplinary studies at Ashoka University.',
    lastVerified: verified,
  },
  {
    id: 'hmun-india',
    title: 'Harvard Model United Nations India',
    organiser: 'Harvard International Relations Council and Worldview',
    category: 'mun',
    levels: ['school'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'School students, typically in grades 8 to 12, registering as a school delegation or as described on the conference site.',
    funding: 'A paid conference. Fee amounts are published during registration. Check official site.',
    deadline: '2027-02-15',
    deadlineNote: 'Priority registration for HMUN India 2027 closes on 15 February 2027.',
    officialUrl: 'https://www.hmunindia.org/',
    summary:
      'HMUN India 2027 is scheduled for 12–15 August in Bengaluru and 19–22 August in Jaipur.',
    lastVerified: verified,
  },
  {
    id: 'iimun',
    title: 'I.I.M.U.N. conferences',
    organiser: "India's International Movement to Unite Nations",
    category: 'mun',
    levels: ['school', 'undergrad'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'School and college students. Conferences run in many Indian cities; each city conference publishes its own registration details.',
    funding: 'Conference fees vary by city and event. Check official site.',
    deadline: null,
    deadlineNote: 'Each conference has its own date. Check official site.',
    officialUrl: 'https://iimun.in/',
    summary:
      'Model UN and related youth conferences held across Indian cities, organised by a youth-run non-profit.',
    lastVerified: verified,
  },
  {
    id: 'hpair',
    title: 'HPAIR conferences',
    organiser: 'Harvard Project for Asian and International Relations',
    category: 'conference',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'paid',
    eligibility:
      'Delegates aged 18 and above. The Harvard Conference and the Asia Conference have separate applications.',
    funding:
      'Delegates pay a conference fee and arrange their own travel and lodging. Merit scholarships are offered in the early-bird round.',
    deadline: null,
    deadlineNote: 'Check official site for the current conference deadline.',
    officialUrl: 'https://www.hpair.org/',
    summary:
      'Student-led conferences at Harvard and in Asia on economic, political and social issues.',
    lastVerified: verified,
  },
  {
    id: 'india-conference-harvard',
    title: 'India Conference at Harvard',
    organiser: 'India Conference at Harvard',
    category: 'conference',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'paid',
    eligibility:
      'Students, professionals and others interested in India. Attendance is by ticket. Separate calls exist for pitch, hackathon and showcase tracks.',
    funding: 'Tickets are sold on the conference site. Check official site for current prices.',
    deadline: null,
    deadlineNote: 'The 2027 conference is scheduled for 27–28 February 2027. Check official site for ticket dates.',
    officialUrl: 'https://indiaconferenceharvard.com/',
    summary:
      'An annual student-led conference at Harvard on India’s public questions, with talks and student competitions.',
    lastVerified: verified,
  },
  {
    id: 'one-young-world',
    title: 'One Young World scholarships',
    organiser: 'One Young World',
    category: 'conference',
    levels: ['undergrad', 'postgrad'],
    locations: ['abroad'],
    cost: 'fully-funded',
    eligibility:
      'Applicants aged 18 to 30 who can show leadership and a commitment to positive change. Each scholarship has its own brief.',
    funding:
      'Selected scholarships cover the Summit place, shared accommodation, meals and travel. Independent delegate places are paid.',
    deadline: '2027-02-24',
    deadlineNote:
      'The scholarships page listed the Generation Regen Challenge 2027 deadline as 24 February 2027. Other awards have their own dates.',
    officialUrl: 'https://www.oneyoungworld.com/scholarships',
    summary:
      'Fully funded places at the One Young World Summit for young leaders, including applicants from India.',
    lastVerified: verified,
  },
  {
    id: 'niti-internship',
    title: 'NITI Aayog Internship Scheme',
    organiser: 'NITI Aayog',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'Undergraduate students who have completed the second year and scored at least 85% in Class 12, or postgraduate and research students with the published marks rules.',
    funding: 'The internship is unpaid. NITI Aayog provides workspace and internet.',
    deadline: '2027-01-10',
    deadlineNote:
      'Applications are accepted only from the 1st to the 10th of each month. The next window closes on 10 January 2027.',
    officialUrl: 'https://www.niti.gov.in/internship',
    summary:
      'A short policy internship in New Delhi for university students. Apply two to six months before the month you want.',
    lastVerified: verified,
  },
  {
    id: 'pm-internship',
    title: 'Prime Minister Internship Scheme',
    organiser: 'Ministry of Corporate Affairs',
    category: 'internship',
    levels: ['school', 'undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Indian youth aged 18 to 25 who are not in full-time employment, with the qualifications listed in the scheme guidelines, from Class 10 upward.',
    funding:
      'Monthly assistance of Rs 9,000, plus a one-time incidental grant of Rs 6,000, under the published pilot guidelines.',
    deadline: null,
    deadlineNote:
      'The published pilot was extended through December 2026, and each company listing has its own closing date. The official portal is pminternship.mca.gov.in. Check official site.',
    officialUrl: 'https://pminternship.mca.gov.in/',
    summary:
      'Paid internships with participating companies across India, listed on the official PM Internship portal.',
    lastVerified: verified,
  },
  {
    id: 'tulip',
    title: 'TULIP urban internships',
    organiser: 'Ministry of Housing and Urban Affairs, with AICTE',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india', 'online'],
    cost: 'partial',
    eligibility:
      'Graduates and students interested in urban governance, applying to postings from urban local bodies and smart cities.',
    funding:
      'Stipends are set by each city or posting. Some roles may be unpaid. Check the listing on the official portal.',
    deadline: null,
    deadlineNote: 'Each posting has its own closing date. Check official site.',
    officialUrl: 'https://internship.aicte-india.org/dashboards/tulip/',
    summary:
      'Internships with municipal bodies and smart cities, covering planning, engineering, mobility and civic work.',
    lastVerified: verified,
  },
  {
    id: 'rbi-summer',
    title: 'RBI Summer Placement',
    organiser: 'Reserve Bank of India',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Indian citizens studying in India, in the penultimate year of a postgraduate or five-year integrated course in listed fields such as economics, finance, law or management. Three-year law students are also eligible.',
    funding: 'A monthly stipend of Rs 25,000 from April 2027. Outstation trainees arrange their own housing.',
    deadline: null,
    deadlineNote:
      'The published window is 15 October to 15 December of the previous year. Check official site for the next window.',
    officialUrl: 'https://opportunities.rbi.org.in/scripts/summer.aspx',
    summary:
      'A summer placement of up to three months in RBI offices, for students in their penultimate year.',
    lastVerified: verified,
  },
  {
    id: 'aicte-internships',
    title: 'AICTE National Internship Portal',
    organiser: 'All India Council for Technical Education',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india', 'online'],
    cost: 'partial',
    eligibility:
      'Students of recognised institutions who register on the portal. Each internship sets its own course and skill requirements.',
    funding:
      'Some listings are paid and some are unpaid. The stipend is shown on each posting. Registration is free.',
    deadline: null,
    deadlineNote: 'Each internship has its own closing date. Check official site.',
    officialUrl: 'https://internship.aicte-india.org/',
    summary:
      'A government portal of internships with companies, public bodies and other organisations, including remote roles.',
    lastVerified: verified,
  },
  {
    id: 'mea-internship',
    title: 'MEA Internship Programme',
    organiser: 'Ministry of External Affairs',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'partial',
    eligibility:
      'Check the official portal for the current qualification, age and domicile rules for each internship track, including the international-law track.',
    funding:
      'An honorarium of Rs 10,000 a month, plus one-time economy travel support up to the published ceiling. Interns arrange their own stay in Delhi.',
    deadline: null,
    deadlineNote: 'Check official site for the current application window.',
    officialUrl: 'https://internship.mea.gov.in/',
    summary:
      'Internships with the Ministry of External Affairs, with a monthly honorarium and limited travel support.',
    lastVerified: verified,
  },
  {
    id: 'nalsa-internship',
    title: 'NALSA Law Internship Programme',
    organiser: 'National Legal Services Authority',
    category: 'internship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'Students in a three-year LL.B. or five-year integrated law course at a recognised institution. Preference goes to later-year students.',
    funding: 'The programme notice describes a one-month internship. Confirm whether any honorarium is offered on the official page.',
    deadline: null,
    deadlineNote:
      'Applications open for a set window before each internship month. Check official site for the current month.',
    officialUrl: 'https://nalsa.gov.in/internship-programme-2026/',
    summary:
      'A one-month internship in New Delhi for law students, covering legal services and access to justice.',
    lastVerified: verified,
  },
  {
    id: 'aiims-rishikesh-externship',
    title: 'AIIMS Rishikesh externship',
    organiser: 'All India Institute of Medical Sciences, Rishikesh',
    category: 'externship',
    levels: ['undergrad', 'postgrad'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'Undergraduate and postgraduate students sponsored by a government-affiliated institution, an institute with an MoU, or an NMC-recognised private or deemed medical college. Applications go through the home institution.',
    funding:
      'A bench fee of Rs 10,000 a month, with possible exemption for government and MoU institutes. Hostel accommodation is not provided.',
    deadline: null,
    deadlineNote: 'Apply through your institution. Check official site for current guidelines.',
    officialUrl: 'https://aiimsrishikesh.edu.in/a1_1/wp-content/uploads/2025/04/GuidelinesForExternship.pdf',
    summary:
      'A supervised clinical observation placement of up to six months. Hands-on patient care is not permitted.',
    lastVerified: verified,
  },
  {
    id: 'aiims-delhi-observership',
    title: 'AIIMS New Delhi observership for Indian nationals',
    organiser: 'All India Institute of Medical Sciences, New Delhi',
    category: 'externship',
    levels: ['postgrad'],
    locations: ['india'],
    cost: 'paid',
    eligibility:
      'Candidates sponsored by government institutions, government-funded autonomous bodies or defence services. Faculty of recognised private medical colleges may also apply. Undergraduate students are not eligible for this observership.',
    funding:
      'Indian nationals are charged Rs 2,000 a month. Defence-sponsored candidates are not charged. Hostel accommodation is not provided.',
    deadline: null,
    deadlineNote: 'Dates are agreed with the department. Check official site.',
    officialUrl: 'https://www.aiims.edu/index.php/en/academic-section-training',
    summary:
      'Short or long observerships at AIIMS New Delhi for sponsored postgraduate trainees and faculty. Hands-on clinical work is not allowed.',
    lastVerified: verified,
  },
]

export function getOpportunity(id: string) {
  return opportunities.find((item) => item.id === id)
}
