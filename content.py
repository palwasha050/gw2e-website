"""Initial English content. Saved edits in the admin panel override individual fields."""
pages={}
def page(path,heading,seo,intro,image,alt,sections=(),description='',label='',**extra):
    pages[path]=dict(heading=heading,title=seo,intro=intro,image=image,alt=alt,sections=sections,
                     description=description or intro,label=label,**extra)
page('','Waste in.\nPower out.','Waste-to-Energy Systems | Global Waste 2 Energy',
     'The Harris Multi-Jet Burner turns residual waste into heat for direct use or electricity generation.',
     'hall','Visualisation of the red and silver Harris Multi-Jet Burner',
     description='Explore GW2E’s containerised waste-to-energy systems. Compare the Green and Red Machines, see the patented auger in action and request a demonstration.',label='Waste-to-energy technology')
steps=[
('Prepare the waste','The process starts with a sample. Its moisture, composition and size determine what can go forward. At the demonstration site a conveyor carries shredded material to the inlet at the end of the machine.','feed','Shredded material on the inclined feed belt'),
('Mix and move','The feed drum delivers material to the chamber. Inside, a rotating screw called an auger moves and mixes the waste. Air enters through holes along its hollow shaft.','flow','Illustrated cross-section of the perforated auger'),
('Recover heat','Combustion releases heat. A heat exchanger can transfer it to water or steam for a factory, laundry or local heating network. The right equipment depends on the demand at the site.','heat','View through the chamber inspection opening'),
('Generate electricity','A steam turbine or organic Rankine cycle (ORC) unit can drive a generator. An integrated system can also supply useful heat alongside power. The burner alone produces heat.','generator','Illustration of the turbine and separate electrical generator')]
page('technology','From waste to energy','Harris Multi-Jet Burner | How waste becomes energy',
     'Follow prepared waste from the end inlet through the patented rotating auger and into a system designed to recover heat and generate power.','inside','Harris Multi-Jet cutaway illustration',steps,label='Technology')
page('machines','Compare the machines','Green vs Red Machine | Waste-to-energy systems',
     'See how the Green Machine prototype helped test the burner technology and compare its design with the high-temperature Red Machine.','side','Side of the finished Red Machine',label='Product range')
specs=[
('Application','Energy recovery prototype','High-temperature treatment'),
('Feed profile','Assessed residuals and biomass','Specialist streams subject to approval'),
('Operating design','Containerised, continuous duty','High-temperature combustion'),
('Temperature','Specified for the project','Above 1,000°C observed on a site gauge'),
('Throughput','Sized after feed assessment','Up to 1 tonne/hour design target'),
('Electrical output','Sized to the recovery package','0.5 MW integrated system target'),
('Recovery options','Direct heat, ORC or steam turbine','Direct heat, ORC or steam turbine')]
page('machines/green','Green Machine','Green Machine | One of 14 Harris Multi-Jet prototypes',
     'The Green Machine is one of 14 prototypes our team built to test the Harris Multi-Jet technology and support our patent applications.','green','Green Machine and its access platform at an outdoor site',[
('What the prototypes tested','The team used the prototypes to test how the rotating auger moves and mixes prepared waste while delivering air through its hollow shaft. The site film shows the Green Machine outdoors.'),
('Match the output to the site','A nearby hot-water demand can make direct heat recovery a practical first option. For electricity, we assess the available heat against the needs of a steam turbine or organic Rankine cycle generator.'),
('Plan the installation','Allow for the feed system, emissions controls, residue handling, plant access and the energy connection. The containerised burner is one part of that installation.')],label='One of 14 prototypes')
page('machines/red','Red Machine','Red Machine | High-temperature waste-to-energy unit',
     'The high-temperature Harris Multi-Jet configuration for projects that need a detailed review of specialist waste, combustion conditions and energy recovery.','machine','Finished Red Machine in the workshop',[
('Inside the burner','The conveyor feeds the drum at the end of the casing. The rotating auger then carries material through the hot chamber and distributes combustion air through its shaft.'),
('Temperature in context','GW2E reports that the machine reached 1,000°C within 20 minutes. The highest reading shown is 1,008°C. The images capture individual moments, so the elapsed time comes from the project team.'),
('From heat to electricity','GW2E’s design target pairs one tonne of suitable waste per hour with 0.5 MW of electrical output using a separate recovery package. Waste composition, moisture, conversion efficiency and power consumed on site all affect the result.')],label='High-temperature system')
sectors={
'municipalities':('Municipalities','Municipal waste and local energy recovery','For councils and waste operators, the first question is how much material remains after reuse and recycling, and where the heat could go.','feed','Shredded residual waste on a conveyor',[
('Measure the residual stream','Compare monthly weighbridge records with sample composition. Seasonal garden waste, moisture and recoverable materials can change the energy available from the same tonnage.'),
('Find a nearby heat user','A leisure centre, public building or heat network can provide a regular local load. Compare its daily and seasonal demand with waste collection patterns before sizing the system.'),
('Plan the public review','Identify vehicle routes, operating hours, potential air-quality impacts and the proposed destination for residues. These questions belong in the site assessment from the start.')]),
'industry':('Industry','Industrial waste heat and power recovery','For factories and process plants, match production residues with a useful heat load on the same site.','building','Unpainted burner during fabrication',[
('Separate the production streams','Keep offcuts, packaging and mixed residues distinct in the project inventory. A regular, well-characterised production stream is easier to assess than a single combined waste total.'),
('Map the production shift','Record steam pressure, hot-water temperatures and demand by shift. A large annual heat bill can conceal long periods when there is no demand.'),
('Compare energy routes','Consider direct process heat first. If heat demand is limited, compare electricity generation and combined heat and power against the cost of the extra equipment.')]),
'remote-sites':('Remote sites','Waste-to-energy for remote and off-grid sites','For islands, mines and isolated communities, transport access and local maintenance can shape a project as much as the waste itself.','container-side','Illustration of the burner module inside a 40-foot high-cube container',[
('Check the route','The transport concept places the burner module in a 40-foot high-cube container with the conveyor detached. Confirm packed dimensions, mass, port handling and the final road before booking freight.'),
('Design for local demand','Compare power and hot-water needs with the material available each month. Where supply is intermittent, the project needs a separate plan for backup energy.'),
('Keep the plant serviceable','Consider local operators, spares, access to water, maintenance intervals and how residues leave the site. Ancillary equipment may travel separately.')]),
'humanitarian':('Humanitarian use','Waste management for humanitarian facilities','For field facilities and long-term settlements, a feasibility review starts with the services and trained staff available locally.','full-section','Illustration of the conveyor and burner arrangement',[
('Understand the setting','Map collection points and identify who manages each stream. General site waste and clinical materials need separate assessments.'),
('Check local capacity','Consider space, utilities, operator skills, monitoring and the availability of specialist support. Some sites may be better served by an existing treatment facility.'),
('Define a useful output','A laundry or community facility may need hot water every day. Assess that demand alongside the waste volume, service life and local approvals before considering a system.')])}
page('sectors','Sectors','Waste-to-energy applications by sector',
     'Explore how waste volumes, local infrastructure and energy demand shape projects for public services, industrial sites and remote communities.','building','Harris Multi-Jet production workshop',label='Applications')
for key,v in sectors.items():page('sectors/'+key,*v,label='Sector guide')
waste={
'plastics':('Plastics','Residual film, rigid plastics and mixed packaging each have different energy values. Identify the polymer mix, additives and recycling options before considering energy recovery.','Polymer types, contamination and monthly volume.'),
'rubber':('Rubber','Offcuts, seals and tyre-derived material can contain reinforcing wire, textiles or fillers. Their composition affects both energy recovery and the residue left behind.','Product origin, reinforcement and a material specification.'),
'medical':('Medical waste','A healthcare facility generates several distinct streams. Packaging, clinical waste, sharps and pharmaceuticals cannot be treated as one material. Specialist review and local approvals determine suitability.','Waste classification and existing management arrangements. Exclude patient information.'),
'hazardous':('Hazardous waste','A high chamber temperature alone does not establish suitability for a hazardous stream. Composition, treatment requirements, emissions controls and authorised acceptance conditions need individual review.','Waste code, source process and availability of safety documentation.'),
'biomass':('Biomass & timber','Dry wood offcuts and wet agricultural residues can deliver very different amounts of usable heat. Treated wood needs separate consideration because of coatings and preservatives.','Moisture range, seasonality and any treatments.'),
'rdf':('Refuse-derived fuel','Refuse-derived fuel (RDF) is prepared from sorted residual waste. Its value for a project depends on consistency, moisture, inert material and the energy available per tonne.','Fuel specification, calorific value and expected variation.'),
'paper':('Paper & textiles','Start with reuse and recycling. For remaining paper, card or textile offcuts, coatings, fibre blends and contamination influence the technical assessment.','Fibre types, coatings and proportion unsuitable for recycling.'),
'organics':('Food & organics','High water content can absorb much of the available heat. Compare recovery options for wet residues with alternatives such as anaerobic digestion.','Source, moisture and seasonal quantities.')}
page('waste-streams','Waste streams','Waste stream guide | Plastics, biomass, RDF and more',
     'Identify your material and the information needed for a technical review. Acceptance depends on the waste profile, site equipment and local approvals.','fine-shreds','Illustrative samples of shredded material',label='Material explorer')
for key,(name,details,ask) in waste.items():
 page('waste-streams/'+key,name,name+' | Waste-to-energy assessment',details,'fine-shreds' if key in ['plastics','rubber','medical','hazardous'] else 'feed','Prepared material examples',[('What to include in your enquiry',ask),('How we assess a project','We compare the material profile and available tonnage with the site’s heat or electricity needs. Our team then identifies the information needed to review equipment and emissions controls.')],description=details.split('.')[0]+'. Explore what GW2E needs for a site-specific review.',label='Material guide')
page('evidence','Evidence & patents','Harris Multi-Jet patents and technical evidence',
     'Explore the Harris Multi-Jet patent family, from the UK filing to regional and national grants, and see temperature readings from the Red Machine.','flow','Auger and perforated shaft in a technical illustration',label='Technical library')
page('field-notes','From the workshop','GW2E news and field studies | Harris Multi-Jet',
     'See the Harris Multi-Jet in fabrication and on site, with photographs and observations from the project team.','building','Steel housing before finishing',label='News & field studies')
page('field-notes/red-machine','Building the Red Machine','Red Machine case study | Fabrication and site footage',
     'The workshop photographs show how the stainless housing, support frame and drum come together before the final red panels are fitted.','building','Workshop photograph before painting',[
     ('From workshop to site','The finished machine retains the stepped shape of the bare housing. A separate inclined conveyor delivers prepared material to the inlet at the front.','machine','Finished machine with red panels'),
     ('Following the feed','In the site recording, shredded material travels up a belt between metal guides. Individual waste classifications cannot be established from the footage.','feed','Mixed shreds on the belt'),
     ('Reading the gauges','Four recorded moments show 729.4°C, 856.1°C, 948.9°C and 1,008°C. GW2E reports reaching 1,000°C within 20 minutes. The footage captures individual readings rather than the full interval.','gauges','Four site readings displayed in sequence')],label='Field study')
page('demo','Request a demo','Request a Harris Multi-Jet demonstration | GW2E','Tell us what you would like to see. Our team will contact you to arrange a demonstration.','machine','Red Machine',label='Contact GW2E')
page('quote','Request a quote','Request a waste-to-energy project quote | GW2E','Share a few details about your material and site so we can scope the right configuration.','machine','Red Machine',label='Contact GW2E')
page('privacy','Privacy','Website privacy and enquiry data | GW2E','How Global Waste 2 Energy handles information you provide through this website.','side','Side panel',[
('Enquiries','We use the details you provide, the request type and the referring page or campaign to assess your project and respond. Enquiries are held in the project inbox and may be passed to the team’s configured customer relationship system.'),
('Your information','Only include business contact details and general project information. Please do not include medical records or confidential personal information. To ask about access, correction or deletion, email andrew@globalwaste2energy.com.'),
('Cookies and media','This site uses essential session cookies for form security and administration. It serves video and fonts directly and uses no third-party advertising cookies. External patent and source links have their own privacy policies.')],label='Website information')

for k,im,alt in [
 ('','premiere','Red Machine visualisation based on the workshop photographs'),
 ('technology','combustion','Illustration of the perforated auger carrying shredded material'),
 ('machines','hall','Red Machine product visualisation'),
 ('sectors','island','Illustration of a remote community at dusk'),
 ('sectors/municipalities','city','City skyline and illuminated streets at dusk'),
 ('sectors/industry','plant','Illustration of a heat recovery plant'),
 ('sectors/remote-sites','island','Illustrative view of an isolated coastal village'),
 ('sectors/humanitarian','clinic','Illustration of a field clinic in a mountain valley'),
 ('evidence','combustion','Illustration of the auger and air openings')]:
 pages[k].update(image=im,alt=alt)
