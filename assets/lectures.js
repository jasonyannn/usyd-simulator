// Lecture decks. Two per unit. Slide: [title, bullets, what the lecturer says, big line or null, figure or null]. q: [question, correct, wrong, wrong, wrong]
window.LECTURES={
CHEM1111:[
{t:'Atoms and the periodic table',s:[
['Inside the atom',['Nucleus: protons (+) and neutrons (0)','Electrons (−) in shells around it','Almost all the mass is in the nucleus'],'An atom is mostly empty space. Protons and neutrons sit in a tiny nucleus, and electrons occupy the shells around it.',null,'atom'],
['Atomic number and isotopes',['Atomic number Z = number of protons','Mass number A = protons + neutrons','Isotopes: same Z, different A'],'The number of protons decides the element. Carbon twelve and carbon fourteen are both carbon, because both have six protons.','¹²C  and  ¹⁴C',null],
['Reading the table',['Columns share outer electron counts','Atoms get smaller across a period','Atoms get larger down a group'],'Elements in the same column behave alike because their outer electrons match. That is why sodium and potassium both react so eagerly with water.',null,null],
['Ions',['Metals tend to lose electrons: cations','Non-metals tend to gain them: anions','Sodium is Na, from the Latin natrium'],'Sodium loses one electron and chlorine gains one. Put them together and you get table salt.','Na⁺ + Cl⁻ → NaCl',null]],
q:[['What decides which element an atom is?','Number of protons','Number of neutrons','Number of shells','Its temperature'],['Carbon-12 and carbon-14 are…','Isotopes','Ions','Molecules','Alloys']]},
{t:'Acids, bases and the mole',s:[
['The mole',['A counting unit, like a dozen','One mole = 6.022 × 10²³ particles','Links grams in the lab to atoms'],'A mole is just a very large dozen. It lets us count atoms by weighing them.','n = m / M',null],
['Brønsted–Lowry acids and bases',['Acid: donates a proton (H⁺)','Base: accepts a proton','They always react in pairs'],'An acid gives away a proton and a base accepts it. You never see one without the other.','HCl + H₂O → H₃O⁺ + Cl⁻',null],
['The pH scale',['pH 7 is neutral at 25 °C','Below 7 is acidic, above 7 is basic','Each step is a factor of ten'],'The scale is logarithmic. A solution of p H three has ten times the hydrogen ions of one at p H four.','pH = −log₁₀[H⁺]',null],
['Neutralisation',['Acid + base → salt + water','Titration finds an unknown concentration','An indicator shows the end point'],'In a titration we add base drop by drop until the indicator changes. In the lab, go slower than you think you need to.','c₁V₁ = c₂V₂  (1:1 reaction)',null]],
q:[['A Brønsted–Lowry acid…','Donates a proton','Accepts a proton','Donates a neutron','Has a pH above 7'],['Going from pH 4 to pH 3, the H⁺ concentration…','Rises ten times','Falls ten times','Doubles','Stays the same']]}],
PHYS1001:[
{t:'Newton\'s laws of motion',s:[
['First law: inertia',['No net force, no change in velocity','At rest stays at rest','Moving stays moving, in a straight line'],'Objects do not need a force to keep moving. They need a force to change how they are moving.',null,null],
['Second law',['Net force = mass × acceleration','Force is measured in newtons','1 N = 1 kg·m/s²'],'Push twice as hard and you get twice the acceleration. Double the mass and you get half.','F = ma','fbd'],
['Third law',['Forces come in pairs','Equal size, opposite direction','They act on different objects'],'You push the floor back, and the floor pushes you forward. That is all walking is.','F(A on B) = −F(B on A)',null],
['Worked example',['A 1200 kg car, net force 3000 N','a = F / m','a = 3000 / 1200 = 2.5 m/s²'],'Always draw the free body diagram first. Then find the net force, and only then divide by the mass.','a = 2.5 m/s²',null]],
q:[['A 2 kg mass feels a net force of 10 N. Its acceleration is…','5 m/s²','20 m/s²','12 m/s²','0.2 m/s²'],['Third-law force pairs act on…','Different objects','The same object','Only moving objects','Only heavy objects']]},
{t:'Energy and waves',s:[
['Kinetic and potential energy',['Kinetic: energy of motion','Gravitational: energy of height','Unit: the joule'],'Double your speed and your kinetic energy goes up four times. That is why speed limits matter.','K = ½mv²    U = mgh',null],
['Conservation of energy',['Energy is never created or destroyed','It changes form','Friction turns it into heat'],'A ball at the top of a ramp trades height for speed. The total stays the same, minus what friction turns into heat.','K₁ + U₁ = K₂ + U₂',null],
['Waves',['Wavelength λ, frequency f','Speed = frequency × wavelength','Waves carry energy, not matter'],'A wave moves energy from one place to another, while the water itself mostly bobs up and down.','v = f λ','wave'],
['Light',['Speed in vacuum: about 300,000 km/s','Visible light: about 400 to 700 nm','Red is longer, violet is shorter'],'Sunlight takes a bit over eight minutes to reach us. You are always seeing the Sun as it was.','c ≈ 3.0 × 10⁸ m/s',null]],
q:[['If speed doubles, kinetic energy…','Goes up 4 times','Doubles','Halves','Stays the same'],['Wave speed equals frequency times…','Wavelength','Amplitude','Mass','Time']]}],
MATH1021:[
{t:'Limits and the derivative',s:[
['The idea of a limit',['What value does f(x) approach?','The function need not reach it','Limits make "instantaneous" precise'],'A limit asks where a function is heading, not where it is. That small difference is what calculus is built on.','lim (x→0) sin x / x = 1',null],
['Slope at a point',['Take two points on the curve','Slide one towards the other','The chord becomes the tangent'],'Take the slope between two points and let the gap shrink. In the limit you get the slope of the tangent.','f′(x) = lim (h→0) [f(x+h) − f(x)] / h','tangent'],
['The power rule',['Bring the power down','Reduce the power by one','Works for any real power'],'So x squared becomes two x, and x cubed becomes three x squared.','d/dx xⁿ = n xⁿ⁻¹',null],
['Product and chain rules',['Product: (uv)′ = u′v + uv′','Chain: outside first, then inside','Do not forget the inside derivative'],'The most common mistake in the exam is forgetting the inside derivative. Please do not be that person.','d/dx sin(x²) = 2x cos(x²)',null]],
q:[['The derivative of x³ is…','3x²','x²','3x','x⁴/4'],['The derivative at a point is the slope of the…','Tangent','Chord','x-axis','Normal']]},
{t:'Integration',s:[
['Area under a curve',['Slice the area into thin rectangles','Add them up','Let the width go to zero'],'Integration is adding up infinitely many thin slices. The integral sign is a stretched letter S, for sum.','∫ₐᵇ f(x) dx',null],
['The fundamental theorem',['Integration undoes differentiation','Find F with F′ = f','Evaluate at the ends'],'This theorem links the two halves of calculus. Areas can be found with antiderivatives.','∫ₐᵇ f(x) dx = F(b) − F(a)',null],
['Antiderivatives',['Raise the power by one','Divide by the new power','Add a constant C'],'Never forget the plus C. It is the cheapest mark in the whole exam, and the easiest to lose.','∫ xⁿ dx = xⁿ⁺¹/(n+1) + C,  n ≠ −1',null],
['Worked example',['Area under y = x² from 0 to 3','F(x) = x³/3','F(3) − F(0) = 9'],'Integrate to get x cubed on three. At three that is nine, and at zero it is zero. So the area is nine.','∫₀³ x² dx = 9',null]],
q:[['∫ 2x dx =','x² + C','2 + C','x + C','2x² + C'],['The fundamental theorem links integration with…','Differentiation','Probability','Geometry only','Matrices']]}],
ENGG1111:[
{t:'The engineering design process',s:[
['Start with the problem',['Who is it for?','What must it do?','What limits us: cost, time, safety?'],'Most failed designs solved the wrong problem very well. Talk to the people who will use the thing.',null,null],
['Requirements',['Specific and measurable','"Holds 50 kg", not "strong"','Agreed before you build'],'If you cannot test it, it is not a requirement. It is a wish.',null,null],
['Prototype, test, repeat',['Build cheap and early','Test against the requirements','Change one thing at a time'],'Your first version will be wrong. Make it cheap so that being wrong is cheap as well.','Design → Build → Test → Learn',null],
['Safety and ethics',['Public safety comes first','Factor of safety = strength ÷ load','Speak up when something is unsafe'],'A factor of safety of two means the part can carry twice the expected load. It is there because the real world is untidy.','FoS = failure load / working load',null]],
q:[['Which is a good requirement?','Holds a 50 kg load','Is really strong','Looks nice','Is the best'],['A factor of safety of 2 means the part can carry…','Twice the expected load','Half the load','Two people','No extra load']]},
{t:'Circuits and digital basics',s:[
['Voltage, current, resistance',['Voltage pushes, current flows','Resistance opposes the flow','Volts, amps, ohms'],'Think of water in a pipe. Voltage is the pressure, current is the flow, and resistance is how narrow the pipe is.','V = I R',null],
['Series and parallel',['Series: resistances add','Parallel: total resistance falls','Homes are wired in parallel'],'If your house were wired in series, turning off the kettle would turn off everything.','1/R = 1/R₁ + 1/R₂',null],
['Power',['Power is energy per second','Measured in watts','Heating grows with current squared'],'A two thousand watt kettle on two hundred and thirty volts draws nearly nine amps.','P = V I = I² R',null],
['Binary',['Only two digits: 0 and 1','Each place is a power of two','1010 = 8 + 2 = 10'],'Read from the right: ones, twos, fours, eights. So one zero one zero is eight plus two, which is ten.','1010₂ = 10₁₀',null]],
q:[['A 10 Ω resistor carries 2 A. The voltage is…','20 V','5 V','12 V','0.2 V'],['Binary 110 in decimal is…','6','3','10','4']]}],
MECH1560:[
{t:'Statics and free body diagrams',s:[
['Equilibrium',['Sum of forces = 0','Sum of moments = 0','Then the body stays at rest'],'A bridge is a success when nothing happens. Statics is the study of nothing happening.','ΣF = 0    ΣM = 0',null],
['Free body diagrams',['Isolate one body','Draw every external force','Show directions and angles'],'If you take one skill from this unit, take this. Isolate the body, then draw every force acting on it.',null,'fbd'],
['Moments',['Turning effect of a force','Force × perpendicular distance','Unit: N·m'],'A longer spanner makes the job easier because the same force acts at a greater distance.','M = F d',null],
['Trusses',['Straight members, pinned joints','Members carry tension or compression','Triangles cannot change shape'],'Push on a square frame and it leans over. Push on a triangle and it holds, because its sides fix its angles.',null,'truss']],
q:[['A 20 N force acts 0.5 m from a pivot at right angles. The moment is…','10 N·m','40 N·m','20.5 N·m','4 N·m'],['Trusses use triangles because they…','Hold their shape','Look good','Weigh nothing','Bend easily']]},
{t:'Stress, strain and materials',s:[
['Stress',['Force spread over an area','Unit: the pascal (N/m²)','Small area, high stress'],'A stiletto heel can dent a floor that an elephant would not. Same idea: force divided by area.','σ = F / A',null],
['Strain',['Change in length ÷ original length','It has no units','Usually very small in metals'],'Strain tells you how much something stretched compared with how long it was to begin with.','ε = ΔL / L',null],
['Young\'s modulus',['Stiffness of a material','Slope of the elastic stress–strain line','Steel: about 200 GPa'],'Steel is roughly three times as stiff as aluminium. Stiff is not the same as strong, so do not mix them up.','E = σ / ε',null],
['Elastic and plastic',['Elastic: springs back','Plastic: stays bent','Yield point: where that changes'],'Bend a paper clip a little and it springs back. Bend it too far and you have passed the yield point.',null,null]],
q:[['Stress equals force divided by…','Area','Length','Mass','Time'],['Past its yield point, a metal…','Stays deformed','Springs back fully','Melts','Gets lighter']]}],
BMED1001:[
{t:'The skeleton and muscles',s:[
['The adult skeleton',['206 bones in most adults','Axial: skull, spine, ribs','Appendicular: limbs and girdles'],'Babies start with more, around two hundred and seventy. Many fuse as we grow.',null,null],
['What bones do',['Support and protect','Store calcium','Make blood cells in the marrow'],'Bone is living tissue. It is constantly being broken down and rebuilt, even while you sit here.',null,null],
['Joints',['Hinge: elbow','Ball and socket: shoulder, hip','Cartilage cushions the ends'],'The shoulder trades stability for movement, and that is why it is so easy to dislocate.',null,null],
['Muscles work in pairs',['Muscles pull, they never push','Biceps bends the elbow','Triceps straightens it'],'Tendons join muscle to bone. Ligaments join bone to bone. That one is always in the exam.',null,null]],
q:[['Tendons join…','Muscle to bone','Bone to bone','Skin to muscle','Nerve to bone'],['The hip is which kind of joint?','Ball and socket','Hinge','Fixed','Pivot']]},
{t:'The heart and vessels',s:[
['Four chambers',['Two atria receive blood','Two ventricles pump it out','The left ventricle wall is thickest'],'The left ventricle has to push blood around the whole body, so its wall is the thickest.',null,'heart'],
['Path of the blood',['Body → right side → lungs','Lungs → left side → body','Valves keep it one way'],'Right side to the lungs, left side to the body. The heartbeat you hear is the valves closing.',null,null],
['Vessels',['Arteries carry blood away','Veins bring it back','Capillaries exchange with tissue'],'Arteries go away from the heart. A for artery, A for away.',null,null],
['Coronary arteries',['Supply the heart muscle itself','A blockage can cause a heart attack','Risk: smoking, high blood pressure'],'The heart cannot use the blood passing through its chambers. It relies on its own small arteries.',null,null]],
q:[['Which chamber has the thickest wall?','Left ventricle','Right atrium','Right ventricle','Left atrium'],['Arteries carry blood…','Away from the heart','To the heart','Only to the lungs','Only to the brain']]}],
BMED1002:[
{t:'Homeostasis and hormones',s:[
['Homeostasis',['Keeping internal conditions steady','Temperature, glucose, water, pH','Sensor → control centre → effector'],'Your body runs at about thirty-seven degrees whether you are in this room or on Bondi Beach.',null,null],
['Negative feedback',['A change triggers its own correction','Too hot: sweat','Too cold: shiver'],'It works like a thermostat. When the room gets too warm, the heater turns off.',null,null],
['Blood glucose',['Insulin lowers it','Glucagon raises it','Both come from the pancreas'],'After lunch your glucose rises, insulin is released, and your cells take the sugar up.',null,null],
['When it fails',['Type 1: little or no insulin is made','Type 2: cells respond poorly to insulin','Both raise blood glucose'],'Same symptom, different cause. That is why the treatments are different.',null,null]],
q:[['Insulin makes blood glucose…','Fall','Rise','Stay the same','Disappear'],['Sweating when hot is an example of…','Negative feedback','Positive feedback','Digestion','A reflex arc']]},
{t:'Nerves and signals',s:[
['The neuron',['Dendrites receive','The axon carries the signal','Terminals pass it on'],'Some axons run from the base of your spine right down to your toes. That is one cell, up to a metre long.',null,null],
['The action potential',['Resting: about −70 mV','Sodium rushes in: depolarise','Potassium leaves: repolarise'],'It is all or nothing. A stronger stimulus does not make a bigger spike, it makes more of them.','−70 mV → about +30 mV',null],
['The synapse',['A tiny gap between cells','Neurotransmitters cross it','They bind to receptors'],'The electrical signal becomes a chemical one, crosses the gap, and becomes electrical again.',null,null],
['Breathing and exchange',['Gas exchange happens in the alveoli','Oxygen in, carbon dioxide out','Haemoglobin carries the oxygen'],'Your nerves set your breathing rate, mostly from the level of carbon dioxide in your blood.',null,null]],
q:[['Which ion rushes in to start an action potential?','Sodium','Chloride','Iron','Calcium'],['Gas exchange in the lungs happens in the…','Alveoli','Trachea','Bronchi','Diaphragm']]}],
HSBH1001:[
{t:'What public health does',s:[
['Populations, not patients',['Medicine treats a person','Public health protects a community','Prevention before cure'],'A doctor pulls people out of the river. Public health walks upstream to find out why they are falling in.',null,null],
['John Snow, London, 1854',['Mapped cholera deaths in Soho','They clustered around one water pump','Its handle was removed'],'He mapped the deaths and found the Broad Street pump at the centre. It is a founding story of epidemiology.',null,null],
['Social determinants',['Income, housing, education','Access to care','They shape health before any clinic does'],'Your postcode can say as much about your health as your genes do. That is not fair, and it can be changed.',null,null],
['Levels of prevention',['Primary: stop it starting (vaccines)','Secondary: catch it early (screening)','Tertiary: limit the harm (rehab)'],'Vaccines are primary, screening is secondary, and rehabilitation is tertiary. Learn an example of each.',null,null]],
q:[['Cancer screening is which level of prevention?','Secondary','Primary','Tertiary','None'],['John Snow linked cholera to…','A water pump','Bad air','Rats','Cold weather']]},
{t:'Measuring disease',s:[
['Incidence and prevalence',['Incidence: new cases over time','Prevalence: all cases at one time','A bath: the tap and the water level'],'Incidence is the tap running in. Prevalence is how full the bath is.',null,null],
['The epidemic curve',['Cases plotted over time','R > 1: the outbreak grows','R < 1: it fades'],'If each case leads to more than one new case, the curve climbs. Get it below one and it falls.','R = new cases per case','epi'],
['Herd immunity',['Enough immune people block spread','Protects those who cannot be vaccinated','Measles needs about 95%'],'Measles is so contagious that around nineteen people in twenty need to be immune.',null,null],
['Correlation is not causation',['Two things rising together proves little','Look for confounders','Randomised trials help'],'Ice cream sales and drownings rise together. Ice cream is not to blame. Summer is.',null,null]],
q:[['New cases over a period of time is called…','Incidence','Prevalence','Mortality','Immunity'],['An outbreak grows when R is…','Above 1','Below 1','Exactly 0','Negative']]}],
LAWS1006:[
{t:'Sources of Australian law',s:[
['Two main sources',['Statute: made by parliament','Common law: made by courts','Statute prevails if they conflict'],'When a valid statute and the common law disagree, the statute wins.',null,null],
['The Constitution',['In force from 1 January 1901','Divides Commonwealth and state power','Changed only by referendum'],'A referendum needs a national majority and a majority of states. Few have ever passed.',null,null],
['The court hierarchy',['High Court of Australia at the top','Then appeal and supreme courts','Then district and local courts'],'Lower courts are bound by the courts above them in the same hierarchy.',null,'courts'],
['Precedent',['Ratio decidendi: the binding reason','Obiter dicta: said in passing','Like cases are decided alike'],'The ratio binds. The obiter only persuades. Finding the ratio is most of your first year.',null,null]],
q:[['The binding part of a judgment is the…','Ratio decidendi','Obiter dicta','Headnote','Dissent'],['The Australian Constitution can be changed by…','Referendum','The Prime Minister','The High Court','A petition']]},
{t:'Mabo and native title',s:[
['Before 1992',['The law treated Australia as if it had belonged to no one','First Nations land rights were not recognised','This was a legal fiction'],'For two centuries the common law did not recognise the land rights of the people who were already here.',null,null],
['The case',['Eddie Mabo and other Meriam people','Mer (Murray Island), Torres Strait','Begun in 1982, decided in 1992'],'The case took ten years. Eddie Mabo died in January 1992, five months before the decision.','Mabo v Queensland (No 2)',null],
['The decision',['High Court, six to one','Rejected terra nullius as a basis for the law','Recognised native title'],'Six judges to one held that native title survived British settlement, where the connection had continued and it had not been extinguished.',null,null],
['What followed',['Native Title Act 1993 (Cth)','Claims are decided under that Act','Wik (1996): can coexist with some leases'],'Parliament answered with the Native Title Act. It is a clear example of courts and parliament shaping the law together.',null,null]],
q:[['Mabo (No 2) was decided in…','1992','1901','1967','2008'],['Mabo (No 2) recognised…','Native title','Freedom of speech','Income tax','Trial by jury']]}],
LAWS1012:[
{t:'Negligence',s:[
['What is a tort?',['A civil wrong','The usual remedy is damages','Proved on the balance of probabilities'],'Tort is not about punishment. It is about who should bear the loss.',null,null],
['Elements of negligence',['Duty of care','Breach of that duty','Causation and damage'],'You need all of them. Miss one and the claim fails, however badly the defendant behaved.','Duty → Breach → Causation → Damage',null],
['Donoghue v Stevenson (1932)',['A snail, allegedly, in ginger beer','The manufacturer owed the drinker a duty','Lord Atkin\'s neighbour principle'],'You must take reasonable care to avoid acts which you can reasonably foresee would be likely to injure your neighbour.',null,null],
['Breach',['Was the risk foreseeable?','Was it not insignificant?','What would a reasonable person do?'],'In New South Wales, look at section five B of the Civil Liability Act 2002.','Civil Liability Act 2002 (NSW) s 5B',null]],
q:[['Donoghue v Stevenson involved a snail in…','Ginger beer','A salad','A sandwich','Tea'],['Civil cases are usually proved…','On the balance of probabilities','Beyond reasonable doubt','By a jury vote','By confession']]},
{t:'Trespass and defamation',s:[
['Trespass to the person',['Battery: contact','Assault: fear of imminent contact','False imprisonment: total restraint'],'In tort, assault does not need a touch. Making someone fear an immediate one can be enough.',null,null],
['Trespass to land',['Direct interference with possession','No damage needs to be shown','Consent is a defence'],'You can sue even if nothing was harmed. The interference is the wrong.',null,null],
['Defamation',['Published to someone else','Identifies the person','Harms their reputation'],'A post in a group chat counts as publication. Think before you press send.',null,null],
['Defences',['Justification: substantial truth','Honest opinion','Privilege'],'Truth is a strong defence, but it is the defendant who has to prove it.',null,null]],
q:[['In tort, "battery" requires…','Contact','A weapon','An injury','A witness'],['Which is a defence to defamation?','Truth','Being angry','Being famous','Saying sorry']]}],
LAWS1015:[
{t:'Finding the law',s:[
['Primary and secondary sources',['Primary: cases and legislation','Secondary: textbooks, journals','Cite the primary source for the law'],'Start with a secondary source to learn the area. Finish with the primary source to prove it.',null,null],
['Free databases',['AustLII: cases and legislation','legislation.nsw.gov.au','Federal Register of Legislation'],'AustLII is free and runs out of two Sydney law faculties. Bookmark it today.',null,null],
['Reading a citation',['Parties, year, court, number','HCA = High Court of Australia','[2020] HCA 5 is a neutral citation'],'Square brackets around the year mean you need the year to find the volume or the case.','Smith v Jones [2020] HCA 5',null],
['Is it still good law?',['Has it been overruled?','Has the Act been amended?','Use a citator'],'Nothing ruins a moot faster than relying on a case that was overruled.',null,null]],
q:[['Which is a primary source?','A High Court judgment','A textbook','A blog','A journal article'],['HCA in a citation stands for…','High Court of Australia','Human Claims Act','Head Court Appeal','Hearing Case Archive']]},
{t:'Statutes and legal writing',s:[
['Interpreting statutes',['Text, context and purpose','Read the whole Act','Check the definitions section'],'Start with the words, read them in context, and prefer the meaning that serves the purpose of the Act.','Acts Interpretation Act 1901 (Cth) s 15AA',null],
['Case names',['Italicise the parties','v is said "and" in civil cases','R means the Crown'],'In a civil case we say Smith and Jones, not Smith versus Jones. You will hear it done wrong on television.',null,null],
['IRAC',['Issue, Rule','Application, Conclusion','Most marks are in the application'],'Stating the rule is easy. The marks come from applying it to these facts.','Issue → Rule → Application → Conclusion',null],
['Plain English',['Short sentences','Active voice','One idea per paragraph'],'Good legal writing is clear, not old-fashioned. Nobody has ever complained that advice was too easy to read.',null,null]],
q:[['In IRAC, the A stands for…','Application','Argument','Appeal','Act'],['The modern approach to statutes looks at text, context and…','Purpose','Length','Age','Popularity']]}],
BUSS1000:[
{t:'Strategy basics',s:[
['What a business does',['Creates value for customers','Captures some of it as profit','Profit = revenue − costs'],'If customers would not miss you, you do not have a strategy.','Profit = Revenue − Costs',null],
['Porter\'s five forces',['Rivalry; new entrants; substitutes','Power of buyers','Power of suppliers'],'Michael Porter published this in 1979. It asks why some industries make money and others struggle.',null,null],
['SWOT',['Inside: strengths, weaknesses','Outside: opportunities, threats','A list is not a strategy'],'Everybody knows SWOT. Few people do anything with it afterwards. Be one of the few.',null,null],
['Competitive advantage',['Cheaper, or different','Hard to copy','Beware being stuck in the middle'],'You can win on cost or on difference. Doing neither well is the dangerous place to be.',null,null]],
q:[['In SWOT, threats are…','External','Internal','Always financial','Never real'],['Porter\'s five forces analyse…','An industry','A person','A bank loan','A logo']]},
{t:'Technology and stakeholders',s:[
['Disruption',['Starts simple and cheap','Improves quickly','Overtakes the incumbent'],'A Kodak engineer built a digital camera in 1975. The company filed for bankruptcy protection in 2012.',null,null],
['Platforms',['Connect two sides','More users attract more users','That is a network effect'],'A phone with nobody else on the network is useless. Every new user makes it more valuable for the rest.',null,null],
['Stakeholders',['Customers, staff, owners','Suppliers, community','Their interests can conflict'],'Shareholders are one group of stakeholders. They are not the only one.',null,null],
['Triple bottom line',['People, planet, profit','Coined by John Elkington in the 1990s','Measure what you claim'],'It is easy to print on a poster. The hard part is measuring it honestly.',null,null]],
q:[['A network effect means a product gets better as…','More people use it','It gets older','Its price rises','Fewer people use it'],['The triple bottom line is people, planet and…','Profit','Power','Price','Product']]}],
ACCT1006:[
{t:'The accounting equation',s:[
['The equation',['Assets: what you own or control','Liabilities: what you owe','Equity: what is left'],'This always balances. If yours does not, you have made a mistake, and it is probably a small one.','Assets = Liabilities + Equity','balance'],
['Double entry',['Every transaction has two sides','Debits = credits','Described by Luca Pacioli in 1494'],'Buy a five hundred dollar laptop with cash. One asset goes up, another goes down, and it still balances.','Dr Equipment 500   Cr Cash 500',null],
['Debit and credit',['Debit increases assets and expenses','Credit increases liabilities, equity, income','Not "good" and "bad"'],'Debit just means left and credit just means right. Do not read any feelings into them.',null,null],
['Accrual accounting',['Record income when it is earned','Record expenses when incurred','Not when the cash moves'],'You did the work in June and get paid in July. The income belongs to June.',null,null]],
q:[['Assets are $900 and liabilities are $400. Equity is…','$500','$1,300','$400','$900'],['Under accrual accounting, income is recorded when…','It is earned','Cash arrives','The year ends','You feel like it']]},
{t:'Reading financial statements',s:[
['Three main statements',['Balance sheet: one moment','Income statement: over a period','Cash flow: where the cash went'],'The balance sheet is a photograph. The income statement is a video.',null,null],
['Profit is not cash',['Sales on credit bring no cash yet','Depreciation uses no cash','Profitable firms can still run out'],'Many businesses fail while making a profit on paper, because they run out of cash.',null,null],
['Depreciation',['Spread an asset\'s cost over its life','Straight line: the same each year','A $1000 laptop over 4 years: $250 a year'],'Cost, less what it will be worth at the end, divided by the years of use.','(Cost − residual) / useful life',null],
['Ratios',['Current ratio = current assets ÷ current liabilities','Below 1 can be a warning','Compare with the same industry'],'A number alone tells you little. Compare it with last year, and with competitors.',null,null]],
q:[['Which statement shows a single moment in time?','Balance sheet','Income statement','Cash flow statement','Tax return'],['A $1000 asset, 4 years, no residual. Straight-line depreciation per year is…','$250','$400','$1000','$100']]}],
ECON1001:[
{t:'Supply and demand',s:[
['Demand',['Price up, quantity demanded down','The curve slopes downwards','Income and tastes shift it'],'Moving along the curve and shifting the curve are different things. That distinction is worth marks.',null,null],
['Supply',['Price up, quantity supplied up','The curve slopes upwards','Costs and technology shift it'],'Higher prices make it worth producing more.',null,null],
['Equilibrium',['Where the curves cross','Above it: surplus','Below it: shortage'],'If the price is too high, goods sit on shelves. If it is too low, there is a queue.','Qd = Qs','supply'],
['Worked example',['Frost ruins the banana crop','Supply shifts left','Price rises, quantity falls'],'After Cyclone Larry in 2006, banana prices in Australia rose several times over. Supply shifted left.',null,null]],
q:[['A price above equilibrium causes a…','Surplus','Shortage','Recession','Monopoly'],['Bad weather cuts the crop. Price will…','Rise','Fall','Stay the same','Reach zero']]},
{t:'Choice, elasticity and markets',s:[
['Opportunity cost',['The value of the next best choice','Everything has one','Sitting here costs you something too'],'The cost of this lecture is not just your fees. It is whatever else you would have done with this hour.',null,null],
['Elasticity',['How strongly quantity responds to price','Elastic: a big response','Inelastic: a small one'],'Insulin is inelastic, because people need it. One brand of chips is elastic, because there are others.','PED = %ΔQd / %ΔP',null],
['Thinking at the margin',['Compare the next benefit and cost','Stop when they are equal','Ignore sunk costs'],'If the film is bad, leave. The ticket is already paid for either way.','MB = MC',null],
['Market failure',['Externalities, such as pollution','Public goods','Market power'],'When a cost falls on someone outside the deal, the market produces too much. A tax can correct that.',null,null]],
q:[['The value of the next best alternative is the…','Opportunity cost','Sunk cost','Fixed cost','Marginal cost'],['Demand for essential medicine is usually…','Inelastic','Perfectly elastic','Zero','Random']]}],
ENGL1002:[
{t:'Close reading and the sonnet',s:[
['Close reading',['Look at words before "themes"','Ask why this word, here','Evidence first, claim second'],'Do not tell me what the poem is about. Show me what it does, one word at a time.',null,null],
['The sonnet',['14 lines','Often iambic pentameter','Shakespearean: three quatrains and a couplet'],'Da dum, da dum, da dum, da dum, da dum. Five beats, close to the rhythm of English speech.','ABAB CDCD EFEF GG',null],
['Sonnet 18',['"Shall I compare thee to a summer\'s day?"','The volta: "But thy eternal summer"','The poem claims to outlast time'],'The turn comes at line nine. The poem stops praising a person and begins praising itself.','"So long lives this"',null],
['Writing about it',['Quote briefly','Name the technique','Say what effect it has'],'Quote, technique, effect. If you leave out the effect, you have only made a list.',null,null]],
q:[['A Shakespearean sonnet ends with a…','Couplet','Quatrain','Chorus','Haiku'],['The turn in a sonnet is called the…','Volta','Stanza','Metre','Prologue']]},
{t:'The novel and its narrators',s:[
['Who is speaking?',['First person: "I"','Third person limited','Third person omniscient'],'The first question for any novel: who is telling this, and why should I believe them?',null,null],
['Austen and irony',['Pride and Prejudice, 1813','"It is a truth universally acknowledged…"','She means nearly the opposite'],'The opening line says single rich men want wives. The novel shows families wanting rich single men.',null,null],
['Free indirect style',['Narrator\'s grammar, character\'s voice','No "she thought"','Austen used it brilliantly'],'It slides you inside a character\'s head without announcing it. You may miss it the first time.',null,null],
['Unreliable narrators',['They lie, or miss things','Look for gaps and contradictions','The reader does the detective work'],'When the narrator says "I am not mad", start taking notes.',null,null]],
q:[['Pride and Prejudice was published in…','1813','1605','1922','1984'],['An omniscient narrator…','Knows every character\'s thoughts','Is always the hero','Always lies','Is always a child']]}],
PHIL1011:[
{t:'Knowledge and doubt',s:[
['What is knowledge?',['Classic answer: justified true belief','A lucky guess is not knowledge','Gettier (1963): still not enough'],'Edmund Gettier questioned a very old definition in a paper only three pages long. Your essays may be longer.',null,null],
['Descartes\' method',['Doubt everything you can','Senses, dreams, a deceiving demon','What survives?'],'Could you be dreaming this lecture? Some of you look as though you are.',null,null],
['The cogito',['To doubt is to think','To think, I must exist','That much is certain'],'Even if a demon deceives me about everything, there must be a me to be deceived.','Cogito, ergo sum',null],
['Rationalists and empiricists',['Descartes: reason first','Locke, Hume: experience first','Kant tried to join them'],'Is the mind a blank slate, or does it arrive with some furniture? Kant answered: a little of both.',null,null]],
q:[['"I think, therefore I am" is from…','Descartes','Hume','Plato','Gettier'],['Empiricists say knowledge comes mainly from…','Experience','Reason alone','Dreams','Authority']]},
{t:'How should we act?',s:[
['The trolley problem',['Five people on the track','A lever would divert it to one','Would you pull it?'],'Hands up if you would pull it. Now, would you push someone off a bridge to get the same result? Interesting.',null,'trolley'],
['Consequentialism',['Judge acts by their results','Utilitarians: Bentham, Mill','The greatest good for the greatest number'],'A utilitarian counts up the results. Five is more than one, so pull the lever.',null,null],
['Duty: Kant',['Some acts are wrong in themselves','Act only on rules all could follow','Never use people merely as a means'],'For Kant, using a person merely as a tool is wrong, even when the total comes out better.',null,null],
['Virtue: Aristotle',['Ask what a good person would do','Virtue is a mean between extremes','Courage: between cowardice and rashness'],'You become brave by doing brave things. Character is a habit.',null,null]],
q:[['Judging acts by their results is called…','Consequentialism','Duty ethics','Scepticism','Virtue ethics'],['For Aristotle, courage lies between cowardice and…','Rashness','Kindness','Fear','Wisdom']]}],
HSTY1045:[
{t:'Sydney before and after 1788',s:[
['Gadigal Country',['First Nations people: over 60,000 years','The Gadigal are of the Eora Nation','This campus stands on Gadigal land'],'People taught and learned on this land long before there was any sandstone here.',null,null],
['1770 and 1788',['Cook charted the east coast in 1770','The First Fleet arrived in January 1788','11 ships, over 1,000 people'],'Arthur Phillip judged Botany Bay unsuitable and moved north to Sydney Cove on the twenty-sixth of January.',null,null],
['Impact',['Land taken without treaty','Smallpox outbreak in 1789','Resistance led by Pemulwuy'],'Pemulwuy, a Bidjigal man, led resistance to the colony from about 1790 until he was killed in 1802.',null,null],
['Reading sources',['Who wrote it, and for whom?','Whose voice is missing?','Compare accounts'],'Most written sources from 1788 come from the colonists. Always ask who is not on the page.',null,null]],
q:[['The University\'s Camperdown campus is on the land of the…','Gadigal people','Noongar people','Yolngu people','Palawa people'],['The First Fleet arrived in…','1788','1770','1901','1815']]},
{t:'The Renaissance and print',s:[
['Rebirth',['Began in 14th-century Italy','Renewed interest in Greece and Rome','Florence, Venice, Rome'],'It was not a light switch. Medieval people did not go to bed one night and wake up modern.',null,null],
['Who paid?',['Bankers such as the Medici','The Church','Art as power and piety'],'Behind most great artworks there is someone paying the bill, and usually wanting to be noticed.',null,null],
['The printing press',['Gutenberg, Mainz, around 1450','Movable metal type in Europe','Korea and China had movable type earlier'],'Korea was printing books with metal type decades before Gutenberg. His system then spread across Europe very fast.',null,null],
['Consequences',['Cheaper books, more readers','Luther\'s ideas spread from 1517','Science could be shared and checked'],'Once ideas could be copied quickly, they became very hard to stop.',null,null]],
q:[['The Renaissance began in…','Italy','England','Russia','Spain'],['Gutenberg\'s press dates from around…','1450','1250','1650','1850']]}],
DESA1001:[
{t:'Form, space and brief',s:[
['Read the brief',['Who uses it, and when?','What is the site like?','What feeling should it have?'],'A brief is a set of questions dressed up as instructions.',null,null],
['Form follows function',['Louis Sullivan, 1896','Shape grows from purpose','Later a modernist slogan'],'His exact words were "form ever follows function". People dropped the "ever", which is a shame.',null,null],
['Site and sun',['In Sydney the sun is in the north','Use eaves to block high summer sun','Let low winter sun in'],'We are in the southern hemisphere. Many textbooks are not. Turn your building around.',null,null],
['The crit',['Explain the idea, not the effort','Listen, and write notes','Fix the big thing first'],'Critique is of the work, not of you. Try to sleep the night before. It shows when you have not.',null,null]],
q:[['In Sydney, winter sun comes mostly from the…','North','South','Directly above','It does not'],['"Form ever follows function" was written by…','Louis Sullivan','Jørn Utzon','Zaha Hadid','Andrea Palladio']]},
{t:'Structure as design',s:[
['Beams and columns',['Post and beam: the oldest system','Beams bend: top squeezed, bottom stretched','Longer spans need deeper beams'],'Stone is poor in tension. That is why Greek columns stand so close together.',null,null],
['The arch',['Turns load into compression','Pushes outwards at its base','Needs something to push back'],'An arch wants to spread its feet. Give it buttresses, or it will.',null,'arch'],
['The cantilever',['Fixed at one end only','Top in tension, bottom in compression','Balconies, diving boards'],'A cantilever looks effortless. All of the effort is hidden at the wall.',null,null],
['Opera House shells',['Jørn Utzon, competition won in 1957','Shapes all cut from one sphere','Opened in 1973'],'The breakthrough was geometry. Every shell comes from the surface of the same sphere, so the pieces could be repeated.',null,null]],
q:[['An arch carries its load mainly in…','Compression','Tension','Torsion','Silence'],['The Opera House shells are all cut from a…','Sphere','Cone','Cube','Cylinder']]}],
ARCH1001:[
{t:'From temples to cathedrals',s:[
['Greek orders',['Doric: plain and sturdy','Ionic: scrolls','Corinthian: acanthus leaves'],'Look at the top of the column. Plain, scrolls, or leaves. You can now annoy your friends on holiday.',null,null],
['Roman engineering',['Arches, vaults, domes','Concrete on a huge scale','Pantheon: about 43 m dome'],'The Pantheon is still the largest unreinforced concrete dome in the world, after nearly nineteen centuries.',null,null],
['Gothic',['Pointed arches','Ribbed vaults','Flying buttresses'],'Move the weight outside with buttresses and you can fill the walls with glass.',null,'arch'],
['Gothic Revival at Sydney',['Main Quadrangle, begun in the 1850s','Edmund Blacket, architect','Great Hall opened in 1859'],'The building next door looks medieval, but it is Victorian. And no, it is not Hogwarts. Please stop asking.',null,null]],
q:[['Which order has acanthus leaves?','Corinthian','Doric','Ionic','Tuscan'],['The architect of the Main Quadrangle was…','Edmund Blacket','Jørn Utzon','Harry Seidler','Francis Greenway']]},
{t:'Modernism and after',s:[
['Why modern?',['Steel, glass, reinforced concrete','Lifts made towers possible','Ornament fell out of favour'],'New materials came first. The manifestos came afterwards.',null,null],
['The Bauhaus',['Germany, 1919 to 1933','Founded by Walter Gropius','Art, craft and industry together'],'It lasted only fourteen years, and you are probably sitting on a chair it influenced.',null,null],
['Le Corbusier\'s five points',['Pilotis, roof garden, free plan','Ribbon windows, free façade','Villa Savoye, 1931'],'Lift the house on columns and the walls no longer hold anything up. They can go where you like.',null,null],
['Brutalism',['From béton brut: raw concrete','1950s to 1970s','Loved and hated'],'The name does not come from "brutal". It comes from the French for raw concrete.','béton brut',null]],
q:[['The Bauhaus was founded by…','Walter Gropius','Le Corbusier','Edmund Blacket','Antoni Gaudí'],['Brutalism is named after…','Raw concrete','Brutal wars','A Mr Brutal','Broken glass']]}],
DESA1102:[
{t:'Drawing to think',s:[
['Line weight',['Thick: what is cut through','Thin: what is beyond','Dashed: hidden or overhead'],'Three line weights will improve your drawings more than any software.',null,null],
['Plan, section, elevation',['Plan: cut horizontally, look down','Section: cut vertically','Elevation: a flat view of one face'],'By convention a plan is cut about one point two metres above the floor, so you catch the windows.',null,null],
['Scale',['1:100: 1 cm on paper is 1 m','1:20 for details','Always write the scale'],'At one to one hundred, a door is about eight millimetres wide. If yours is two centimetres, check it.','1 : 100',null],
['One-point perspective',['One horizon, one vanishing point','Depth lines meet at that point','The horizon is at eye level'],'Brunelleschi demonstrated it in Florence about six hundred years ago. All you need is a ruler.',null,'persp']],
q:[['At 1:100, a 5 m wall is drawn…','5 cm long','50 cm long','5 mm long','1 m long'],['A section is a cut made…','Vertically','Horizontally','Diagonally only','By accident']]},
{t:'Making models',s:[
['Why make?',['Models show mistakes early','Quick ones to test ideas','Careful ones to explain them'],'Make ten bad models quickly. One of them will know something you do not.',null,null],
['Materials and tools',['Boxboard, balsa, foam core','A sharp blade is a safer blade','Cut away from your hand'],'Most cuts happen with blunt knives, because you push harder. Change the blade.',null,null],
['Laser cutting and 3D printing',['Laser: flat sheets, very precise','Printer: builds up layers','Never laser-cut PVC'],'PVC releases chlorine compounds when it burns. It is bad for you and terrible for the machine.',null,null],
['Joints',['Butt, lap, mitre, finger','More glue area, more strength','Allow for material thickness'],'Remember the thickness of your material. Every first year forgets this exactly once.',null,null]],
q:[['Which must never go in a laser cutter?','PVC','Plywood','Card','Paper'],['A stronger glued joint usually has…','More glue area','Less glue area','No glue','Bigger gaps']]}]
};
