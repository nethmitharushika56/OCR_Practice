"""Invented CVs with known answers. DEV was used to tune the rules; HOLDOUT was not.

Markup: '# ' name, '## ' heading, '- ' bullet, 'left >> right' puts text at the right margin.
"""

DEV = {
"dev1_classic": dict(font="helv", main="""# Maya Fernando
14 Lake Road, Kandy, Sri Lanka
maya.fernando@example.com | +94 77 555 0142 | linkedin.com/in/maya-fernando-example
## PROFESSIONAL SUMMARY
Software engineer who builds web services for logistics companies and enjoys improving slow systems.
## WORK EXPERIENCE
Senior Software Engineer, Bluewave Systems Ltd >> Mar 2021 - Present
- Built Python and FastAPI services used by 40 warehouses
- Reduced report time from nine minutes to forty seconds
Software Engineer, Orchid Labs >> Jun 2017 - Feb 2021
- Developed React dashboards and PostgreSQL reports
## EDUCATION
BSc Computer Science, University of Peradeniya >> 2013 - 2017
## SKILLS
Python, FastAPI, React, PostgreSQL, Docker, Teamwork, Problem solving
""", truth=dict(name="Maya Fernando", email="maya.fernando@example.com", phone="+94775550142", town="Kandy",
 address="14 Lake Road, Kandy, Sri Lanka", linkedin="linkedin.com/in/maya-fernando-example", years=9.6,
 titles=["Senior Software Engineer", "Software Engineer"], companies=["Bluewave Systems Ltd", "Orchid Labs"],
 quals=["BSc Computer Science"], schools=["University of Peradeniya"], industry="Information Technology",
 skills=["Python", "FastAPI", "React", "PostgreSQL", "Docker", "Teamwork", "Problem solving"])),

"dev2_sidebar": dict(font="helv", side="""## CONTACT
Phone: 07700 900 217
liam.osborne@example.com
Address: 8 Mill Lane, Leeds, LS1 4AB
linkedin.com/in/liam-osborne-example
## KEY SKILLS
- Sage
- Excel
- Payroll
- VAT returns
- Attention to detail
- Time management
## LANGUAGES
English
French
""", main="""# Liam Osborne
## PROFILE
Part-qualified accountant with experience of month-end reporting and payroll for small companies.
## EMPLOYMENT HISTORY
Assistant Accountant
Harlow and Finch Ltd | 04/2019 - Present
- Prepare monthly management accounts for twelve clients
- Run payroll for 230 staff
Accounts Clerk
Northgate Foods plc | 09/2015 - 03/2019
- Processed supplier invoices and bank reconciliations
## EDUCATION
AAT Level 4 Diploma
Leeds City College | 2015
""", truth=dict(name="Liam Osborne", email="liam.osborne@example.com", phone="07700900217", town="Leeds",
 address="8 Mill Lane, Leeds, LS1 4AB", linkedin="linkedin.com/in/liam-osborne-example", years=11.3,
 titles=["Assistant Accountant", "Accounts Clerk"], companies=["Harlow and Finch Ltd", "Northgate Foods plc"],
 quals=["AAT Level 4 Diploma"], schools=["Leeds City College"], industry="Finance and Accounting",
 skills=["Sage", "Excel", "Payroll", "VAT returns", "Attention to detail", "Time management"])),

"dev3_dates_first": dict(font="tiro", main="""# AMINA YUSUF
Staff Nurse
Email: amina.yusuf@example.com
Mobile: +44 7700 900 385
Address: 22 Park View, Bristol, BS6 5QA
## ABOUT ME
Caring nurse with a background in surgical wards and patient education.
## EMPLOYMENT
January 2020 to Present
Staff Nurse
St Brandon Hospital
- Care for up to eight patients on a surgical ward
- Mentor student nurses
August 2016 to December 2019
Healthcare Assistant
Riverside Clinic
- Supported patients with daily care
## QUALIFICATIONS
2016 - 2019
BSc Nursing
University of Bristol
## SKILLS
Clinical: Wound care, Medication, Cannulation
Personal: Communication, Empathy
""", truth=dict(name="Amina Yusuf", email="amina.yusuf@example.com", phone="+447700900385", town="Bristol",
 address="22 Park View, Bristol, BS6 5QA", linkedin=None, years=10.4,
 titles=["Staff Nurse", "Healthcare Assistant"], companies=["St Brandon Hospital", "Riverside Clinic"],
 quals=["BSc Nursing"], schools=["University of Bristol"], industry="Healthcare",
 skills=["Wound care", "Medication", "Cannulation", "Communication", "Empathy"])),

"dev4_company_first": dict(font="tiro", main="""# Marco Bellini
Chef de Partie
Sliema, Malta | +356 9955 0123 | marco.bellini@example.com
## Work History
Harbour View Hotel, Valletta >> 2020 - Present
Chef de Partie
- Lead a team of four in a 200 seat restaurant
- Plan the seasonal menu with the head chef
Trattoria Lucia >> 2016 - 2020
Commis Chef
- Prepared starters and pasta for the kitchen
## Education and Training
Diploma in Culinary Arts, Institute of Tourism Studies, 2016
## Core Skills
Menu planning; Food safety; Stock control; Leadership
## Interests
Cycling and photography
""", truth=dict(name="Marco Bellini", email="marco.bellini@example.com", phone="+35699550123", town="Sliema",
 address="Sliema, Malta", linkedin=None, years=11.0,
 titles=["Chef de Partie", "Commis Chef"], companies=["Harbour View Hotel", "Trattoria Lucia"],
 quals=["Diploma in Culinary Arts"], schools=["Institute of Tourism Studies"], industry="Hospitality and Tourism",
 skills=["Menu planning", "Food safety", "Stock control", "Leadership"])),
}

HOLDOUT = {
"hold1_marketing": dict(font="helv", main="""# Sofia Lindqvist
Digital Marketing Manager
sofia.lindqvist@example.com  |  (555) 013-4478  |  Portland, OR  |  www.linkedin.com/in/sofia-lindqvist-example
## Objective
Marketing manager seeking a senior role where data and creative work meet.
## Professional Experience
Digital Marketing Manager at Fernhill Outdoor Co. >> Sept 2019 - Present
- Grew organic traffic by 85 percent through SEO and content
- Manage a yearly campaign budget of 400,000 dollars
Marketing Coordinator at Brightside Media >> May 2015 - Aug 2019
- Ran email campaigns and social media calendars
Marketing Intern at City Arts Trust >> Jan 2015 - Apr 2015
- Wrote copy for the events brochure
## Education
Bachelor of Arts in Communications >> 2011 - 2015
Portland State University
## Technical Skills
Google Analytics, HubSpot, SEO, Photoshop
## Soft Skills
Negotiation, Creativity
""", truth=dict(name="Sofia Lindqvist", email="sofia.lindqvist@example.com", phone="5550134478", town="Portland",
 address="Portland, OR", linkedin="linkedin.com/in/sofia-lindqvist-example", years=12.0,
 titles=["Digital Marketing Manager", "Marketing Coordinator", "Marketing Intern"],
 companies=["Fernhill Outdoor Co", "Brightside Media", "City Arts Trust"],
 quals=["Bachelor of Arts in Communications"], schools=["Portland State University"], industry="Marketing and Media",
 skills=["Google Analytics", "HubSpot", "SEO", "Photoshop", "Negotiation", "Creativity"])),

"hold2_teacher": dict(font="tiro", main="""# CURRICULUM VITAE
Name: Daniel Okoro
Address: Flat 3, 41 Queen Street, Cardiff, CF10 2BU
Telephone: 029 2018 0456
E-mail: d.okoro@example.com
## Personal Statement
Enthusiastic mathematics teacher who makes hard topics simple. I run the school chess club.
## Career History
Mathematics Teacher
Whitchurch Vale High School
September 2018 - present
- Teach mathematics to pupils aged 11 to 18
- Lead the numeracy programme across the school
Teaching Assistant
Penarth Road Primary School
September 2016 - August 2018
- Supported small groups in the classroom
## Academic Background
PGCE Secondary Mathematics, Cardiff University, 2018
BSc Mathematics, Swansea University, 2016
## Skills
- Classroom management
- Lesson planning
- Microsoft Office
## References
Available on request
""", truth=dict(name="Daniel Okoro", email="d.okoro@example.com", phone="02920180456", town="Cardiff",
 address="Flat 3, 41 Queen Street, Cardiff, CF10 2BU", linkedin=None, years=10.3,
 titles=["Mathematics Teacher", "Teaching Assistant"], companies=["Whitchurch Vale High School", "Penarth Road Primary School"],
 quals=["PGCE Secondary Mathematics", "BSc Mathematics"], schools=["Cardiff University", "Swansea University"],
 industry="Education", skills=["Classroom management", "Lesson planning", "Microsoft Office"])),

"hold3_sidebar_dev": dict(font="helv", dark=True, side="""## Contact
priya.nair@example.com
+91 98765 00123
Kochi, India
linkedin.com/in/priya-nair-example
## Skills
Java
Spring Boot
Kubernetes
AWS
MySQL
Collaboration
## Languages
English, Malayalam
## Interests
Trekking
""", main="""# Priya Nair
Backend Developer
## About
Backend developer focused on payment systems with high traffic and strict uptime needs.
## Experience
Backend Developer >> 07/2020 - Present
Coral Payments Pvt
- Design Java services that process two million payments a day
- Moved the platform to Kubernetes on AWS
Junior Developer >> 01/2018 - 06/2020
Tidewater Technologies
- Maintained MySQL databases and internal tools
## Education
B.Tech Information Technology >> 2013 - 2017
Cochin Institute of Science
""", truth=dict(name="Priya Nair", email="priya.nair@example.com", phone="+919876500123", town="Kochi",
 address="Kochi, India", linkedin="linkedin.com/in/priya-nair-example", years=9.0,
 titles=["Backend Developer", "Junior Developer"], companies=["Coral Payments Pvt", "Tidewater Technologies"],
 quals=["B.Tech Information Technology"], schools=["Cochin Institute of Science"], industry="Information Technology",
 skills=["Java", "Spring Boot", "Kubernetes", "AWS", "MySQL", "Collaboration"])),

"hold4_site": dict(font="helv", main="""# Tomasz Zielinski
17 Harbour Street, Cork, Ireland
Mob: +353 85 555 0199   Email: t.zielinski@example.com
## Career Summary
Site supervisor with a strong safety record on housing and road projects.
## Employment History
Site Supervisor - Greenrock Construction Ltd (2017 - Present)
- Supervise crews of up to 25 on housing projects
- Hold weekly safety meetings
Carpenter - Lee Valley Joinery (2012 - 2017)
- Fitted roofs, floors and staircases
Apprentice Carpenter - Lee Valley Joinery (2009 - 2012)
- Learned joinery on residential sites
## Qualifications
Advanced Certificate in Carpentry, Cork Training College, 2012
## Key Skills
AutoCAD, Site safety, Scheduling, Reading drawings, Team leadership
""", truth=dict(name="Tomasz Zielinski", email="t.zielinski@example.com", phone="+353855550199", town="Cork",
 address="17 Harbour Street, Cork, Ireland", linkedin=None, years=18.0,
 titles=["Site Supervisor", "Carpenter", "Apprentice Carpenter"],
 companies=["Greenrock Construction Ltd", "Lee Valley Joinery", "Lee Valley Joinery"],
 quals=["Advanced Certificate in Carpentry"], schools=["Cork Training College"], industry="Construction and Engineering",
 skills=["AutoCAD", "Site safety", "Scheduling", "Reading drawings", "Team leadership"])),

"hold5_retail": dict(font="tiro", main="""# Grace van der Merwe
Cape Town, South Africa
grace.vdm@example.com
021 555 0187
## Profile
Friendly store manager with nine years in fashion retail.
## Relevant Experience
STORE MANAGER
Marula Clothing | Cape Town | Nov 2020 – Present
- Manage 18 staff and a yearly sales target
- Cut stock losses by a third
SALES ASSISTANT
Marula Clothing | Cape Town | Feb 2016 – Oct 2020
- Served customers and handled the till
## Education
National Senior Certificate
Table View High School, 2015
## Skills
Merchandising | Rostering | Cash handling | Customer service
""", truth=dict(name="Grace van der Merwe", email="grace.vdm@example.com", phone="0215550187", town="Cape Town",
 address="Cape Town, South Africa", linkedin=None, years=10.9,
 titles=["Store Manager", "Sales Assistant"], companies=["Marula Clothing", "Marula Clothing"],
 quals=["National Senior Certificate"], schools=["Table View High School"], industry="Retail and Sales",
 skills=["Merchandising", "Rostering", "Cash handling", "Customer service"])),
}

# Written before the fixes prompted by HOLDOUT, and scored once with the final code.
FINAL = {
"final1_logistics": dict(font="helv", main="""# Hannah Brandt
Rotterdam, Netherlands
+31 6 5550 1428 | hannah.brandt@example.com
linkedin.com/in/hannah-brandt-example
## About Me
Logistics planner who keeps freight moving across four ports.
## Employment Experience
Logistics Planner >> Feb 2022 - Present
Maasvlakte Freight Group
- Plan 90 truck deliveries a day
- Negotiate transport rates with carriers
Warehouse Coordinator >> Oct 2018 - Jan 2022
Delta Storage Solutions
- Ran the night shift in a 12,000 pallet warehouse
## Education
BA Supply Chain Management, Rotterdam Business School >> 2014 - 2018
## Competencies
SAP, Route planning, Forklift licence, Excel, Negotiation
""", truth=dict(name="Hannah Brandt", email="hannah.brandt@example.com", phone="+31655501428", town="Rotterdam",
 address="Rotterdam, Netherlands", linkedin="linkedin.com/in/hannah-brandt-example", years=8.3,
 titles=["Logistics Planner", "Warehouse Coordinator"], companies=["Maasvlakte Freight Group", "Delta Storage Solutions"],
 quals=["BA Supply Chain Management"], schools=["Rotterdam Business School"], industry="Logistics and Transport",
 skills=["SAP", "Route planning", "Forklift licence", "Excel", "Negotiation"])),

"final2_hr_sidebar": dict(font="tiro", dark=True, side="""## Contact Details
Tel: 01632 960 733
owen.pryce@example.com
5 Castle Street, Swansea
## Core Competencies
Recruitment
Onboarding
Payroll
Employment law
Conflict resolution
## Hobbies
Rugby
Choir
""", main="""# Owen Pryce
HR Officer
## Personal Profile
HR officer who has supported growing teams in the public and private sector.
## Career History
HR Officer
Gower Housing Trust
03/2020 - Present
- Lead recruitment for 60 posts a year
- Advise managers on policy
HR Assistant
Tawe Valley Council
06/2016 - 02/2020
- Kept staff records and arranged interviews
## Education
Diploma in Human Resource Practice
Gower College Swansea, 2016
""", truth=dict(name="Owen Pryce", email="owen.pryce@example.com", phone="01632960733", town="Swansea",
 address="5 Castle Street, Swansea", linkedin=None, years=10.6,
 titles=["HR Officer", "HR Assistant"], companies=["Gower Housing Trust", "Tawe Valley Council"],
 quals=["Diploma in Human Resource Practice"], schools=["Gower College Swansea"], industry="Human Resources",
 skills=["Recruitment", "Onboarding", "Payroll", "Employment law", "Conflict resolution"])),

"final3_data": dict(font="helv", main="""# WEI LING TAN
Data Analyst
Singapore | weiling.tan@example.com | +65 8555 0172
## Professional Profile
Data analyst turning sales and web data into clear decisions.
## Work Experience
Data Analyst, Merlion Insurance Group, Jan 2021 - Present
- Build Python and SQL reports for the data team
- Maintain the cloud database
Junior Data Analyst, Kallang Software, Jul 2018 - Dec 2020
- Tested web dashboards and database queries
## Education
M.Sc. Data Science, National Institute of Analytics, 2018
B.Sc. Statistics, Kallang University, 2016
## Technical Skills
Python, SQL, Tableau, Power BI
## Languages
English, Mandarin
""", truth=dict(name="Wei Ling Tan", email="weiling.tan@example.com", phone="+6585550172", town="Singapore",
 address="Singapore", linkedin=None, years=8.5,
 titles=["Data Analyst", "Junior Data Analyst"], companies=["Merlion Insurance Group", "Kallang Software"],
 quals=["M.Sc. Data Science", "B.Sc. Statistics"], schools=["National Institute of Analytics", "Kallang University"],
 industry="Information Technology", skills=["Python", "SQL", "Tableau", "Power BI"])),

"final4_support": dict(font="tiro", main="""# Rosa Camilleri
Address: 31 Triq il-Kbira, Mosta, Malta
Contact: +356 7955 0164
Email: rosa.camilleri@example.com
## Summary
Customer service agent with experience in retail and telecoms.
## Work History
2021 - Present
Customer Service Agent
Azure Window Telecom Ltd
- Answer 70 customer calls a day
2018 - 2021
Shop Assistant
Mosta Dome Store
- Served customers and managed stock
- Trained new sales staff
## Qualifications
O-Levels
St Agatha Secondary School
2017
## Skills
- Communication
- CRM software
- Cash handling
""", truth=dict(name="Rosa Camilleri", email="rosa.camilleri@example.com", phone="+35679550164", town="Mosta",
 address="31 Triq il-Kbira, Mosta, Malta", linkedin=None, years=9.0,
 titles=["Customer Service Agent", "Shop Assistant"], companies=["Azure Window Telecom Ltd", "Mosta Dome Store"],
 quals=["O-Levels"], schools=["St Agatha Secondary School"], industry="Retail and Sales",
 skills=["Communication", "CRM software", "Cash handling"])),
}
