"""
IIIT Hyderabad - RDF/OWL Generator
Converts scraped data into an OWL ontology file with individuals.
Output: iiith.owl (RDF/XML format, viewable in Protégé)
"""

import json
import re
from rdflib import Graph, Literal, Namespace, RDF, RDFS, OWL, XSD, URIRef, BNode
from rdflib.namespace import FOAF, DCTERMS

# ──────────────────────────────────────────────
# NAMESPACES
# ──────────────────────────────────────────────
# Main namespace for the IIITH ontology
IIITH = Namespace("http://www.semanticweb.org/iiith#")
# Master OWL namespace (shared vocabulary across all 3 IIITs)
MOWL = Namespace("http://www.semanticweb.org/mowl#")


def sanitize_uri(name):
    """Convert a name into a valid URI fragment."""
    s = re.sub(r'[^a-zA-Z0-9_]', '_', name.strip())
    s = re.sub(r'_+', '_', s).strip('_')
    return s


def build_ontology(data):
    """Build the full OWL ontology graph from collected data."""
    g = Graph()

    # Bind prefixes for readability
    g.bind("iiith", IIITH)
    g.bind("mowl", MOWL)
    g.bind("owl", OWL)
    g.bind("rdfs", RDFS)
    g.bind("rdf", RDF)
    g.bind("xsd", XSD)
    g.bind("foaf", FOAF)
    g.bind("dcterms", DCTERMS)

    # ──────────────────────────────────────────
    # ONTOLOGY DECLARATION
    # ──────────────────────────────────────────
    onto_uri = URIRef("http://www.semanticweb.org/iiith")
    g.add((onto_uri, RDF.type, OWL.Ontology))
    g.add((onto_uri, RDFS.label, Literal("IIIT Hyderabad Ontology")))
    g.add((onto_uri, RDFS.comment, Literal("Ontology for IIIT Hyderabad containing institutional data including departments, faculty, programs, courses, research centres, events and facilities.")))
    g.add((onto_uri, OWL.versionInfo, Literal("1.0")))

    # Import master OWL (optional, shows linkage)
    g.add((onto_uri, OWL.imports, URIRef("http://www.semanticweb.org/mowl")))

    # ──────────────────────────────────────────
    # CLASS DEFINITIONS
    # ──────────────────────────────────────────
    classes = {
        "h_Institution": "An educational institution",
        "h_Department": "An academic department within an institution",
        "h_Program": "An academic degree program offered by an institution",
        "h_Faculty": "A faculty member / professor at the institution",
        "h_Course": "A course offered as part of academic curriculum",
        "h_ResearchCentre": "A research centre or lab within the institution",
        "h_Event": "An event or activity organized by the institution",
        "h_Facility": "A facility / infrastructure available at the institution",
    }

    for cls_name, comment in classes.items():
        cls_uri = MOWL[cls_name]
        g.add((cls_uri, RDF.type, OWL.Class))
        g.add((cls_uri, RDFS.label, Literal(cls_name)))
        g.add((cls_uri, RDFS.comment, Literal(comment)))

    # ──────────────────────────────────────────
    # DATATYPE PROPERTIES
    # ──────────────────────────────────────────
    datatype_props = {
        "h_institutionName": ("Name of the institution", XSD.string),
        "h_abbreviation": ("Abbreviation / short name", XSD.string),
        "h_establishedYear": ("Year the institution was established", XSD.gYear),
        "h_institutionType": ("Type of institution (University, Deemed, etc.)", XSD.string),
        "h_location": ("Location / address", XSD.string),
        "h_pincode": ("Postal pin code", XSD.string),
        "h_website": ("Official website URL", XSD.anyURI),
        "h_phone": ("Contact phone number", XSD.string),
        "h_affiliation": ("Affiliation details", XSD.string),
        "h_campusArea": ("Campus area in acres", XSD.string),
        "h_motto": ("Motto of the institution", XSD.string),
        "h_ranking": ("Rankings information", XSD.string),

        "h_departmentName": ("Name of the department", XSD.string),
        "h_departmentAbbreviation": ("Abbreviation of the department", XSD.string),
        "h_departmentURL": ("Department website URL", XSD.anyURI),
        "h_departmentDescription": ("Description of the department", XSD.string),

        "h_programName": ("Name of the program", XSD.string),
        "h_programLevel": ("Level: Undergraduate, Postgraduate, Doctoral", XSD.string),
        "h_programDuration": ("Duration of the program", XSD.string),
        "h_programType": ("Type: B.Tech, M.Tech, PhD, etc.", XSD.string),

        "h_facultyName": ("Name of the faculty member", XSD.string),
        "h_designation": ("Academic designation / title", XSD.string),
        "h_email": ("Email address", XSD.string),
        "h_researchAreas": ("Research areas / interests", XSD.string),
        "h_profileURL": ("URL to faculty profile page", XSD.anyURI),

        "h_courseCode": ("Course code", XSD.string),
        "h_courseName": ("Name of the course", XSD.string),
        "h_credits": ("Number of credits", XSD.integer),
        "h_courseLevel": ("Level: Undergraduate or Postgraduate", XSD.string),
        "h_courseType": ("Type: Core or Elective", XSD.string),

        "h_centreName": ("Name of the research centre", XSD.string),
        "h_centreAbbreviation": ("Abbreviation of the research centre", XSD.string),
        "h_researchFocus": ("Focus areas of the research centre", XSD.string),
        "h_centreURL": ("URL of the research centre", XSD.anyURI),

        "h_eventName": ("Name of the event", XSD.string),
        "h_eventType": ("Type of event/facility", XSD.string),
        "h_description": ("Description", XSD.string),
        "h_frequency": ("Frequency of occurrence", XSD.string),
    }

    for prop_name, (comment, datatype) in datatype_props.items():
        prop_uri = MOWL[prop_name]
        g.add((prop_uri, RDF.type, OWL.DatatypeProperty))
        g.add((prop_uri, RDFS.label, Literal(prop_name)))
        g.add((prop_uri, RDFS.comment, Literal(comment)))
        g.add((prop_uri, RDFS.range, datatype))

    # ──────────────────────────────────────────
    # OBJECT PROPERTIES
    # ──────────────────────────────────────────
    object_props = {
        "h_hasDepartment": ("h_Institution", "h_Department", "Institution has a department"),
        "h_hasProgram": ("h_Institution", "h_Program", "Institution offers a program"),
        "h_hasFaculty": ("h_Institution", "h_Faculty", "Institution employs a faculty member"),
        "h_hasCourse": ("h_Department", "h_Course", "Department offers a course"),
        "h_hasResearchCentre": ("h_Institution", "h_ResearchCentre", "Institution has a research centre"),
        "h_hasEvent": ("h_Institution", "h_Event", "Institution organizes an event"),
        "h_hasFacility": ("h_Institution", "h_Facility", "Institution has a facility"),

        "h_belongsToDepartment": ("h_Faculty", "h_Department", "Faculty belongs to a department"),
        "h_offeredByDepartment": ("h_Program", "h_Department", "Program is offered by a department"),
        "h_taughtInDepartment": ("h_Course", "h_Department", "Course is taught in a department"),
        "h_headedBy": ("h_Department", "h_Faculty", "Department is headed by a faculty member"),
        "h_directedBy": ("h_ResearchCentre", "h_Faculty", "Research centre is directed by a faculty member"),
        "h_directorOf": ("h_Institution", "h_Faculty", "Director of the institution"),
    }

    for prop_name, (domain, range_, comment) in object_props.items():
        prop_uri = MOWL[prop_name]
        g.add((prop_uri, RDF.type, OWL.ObjectProperty))
        g.add((prop_uri, RDFS.label, Literal(prop_name)))
        g.add((prop_uri, RDFS.comment, Literal(comment)))
        g.add((prop_uri, RDFS.domain, MOWL[domain]))
        g.add((prop_uri, RDFS.range, MOWL[range_]))

    # ──────────────────────────────────────────
    # INDIVIDUALS
    # ──────────────────────────────────────────

    # 1. INSTITUTION
    inst = data["institution"]
    inst_uri = IIITH["IIIT_Hyderabad"]
    g.add((inst_uri, RDF.type, MOWL.h_Institution))
    g.add((inst_uri, RDF.type, OWL.NamedIndividual))
    g.add((inst_uri, RDFS.label, Literal(inst["name"])))
    g.add((inst_uri, MOWL.h_institutionName, Literal(inst["name"])))
    g.add((inst_uri, MOWL.h_abbreviation, Literal(inst["abbreviation"])))
    g.add((inst_uri, MOWL.h_establishedYear, Literal(inst["established"], datatype=XSD.gYear)))
    g.add((inst_uri, MOWL.h_institutionType, Literal(inst["type"])))
    g.add((inst_uri, MOWL.h_location, Literal(inst["location"])))
    g.add((inst_uri, MOWL.h_pincode, Literal(inst["pincode"])))
    g.add((inst_uri, MOWL.h_website, Literal(inst["website"], datatype=XSD.anyURI)))
    g.add((inst_uri, MOWL.h_phone, Literal(inst["phone"])))
    g.add((inst_uri, MOWL.h_affiliation, Literal(inst["affiliation"])))
    g.add((inst_uri, MOWL.h_campusArea, Literal(inst["campus_area"])))
    g.add((inst_uri, MOWL.h_motto, Literal(inst["motto"])))
    g.add((inst_uri, MOWL.h_ranking, Literal(inst["rankings"])))

    # Map department names -> URIs for linking
    dept_uri_map = {}

    # 2. DEPARTMENTS
    for dept in data["departments"]:
        uri_frag = sanitize_uri(dept["name"])
        dept_uri = IIITH[f"Dept_{uri_frag}"]
        dept_uri_map[dept["name"]] = dept_uri

        g.add((dept_uri, RDF.type, MOWL.h_Department))
        g.add((dept_uri, RDF.type, OWL.NamedIndividual))
        g.add((dept_uri, RDFS.label, Literal(dept["name"])))
        g.add((dept_uri, MOWL.h_departmentName, Literal(dept["name"])))
        g.add((dept_uri, MOWL.h_departmentAbbreviation, Literal(dept["abbreviation"])))
        g.add((dept_uri, MOWL.h_departmentURL, Literal(dept["url"], datatype=XSD.anyURI)))
        g.add((dept_uri, MOWL.h_departmentDescription, Literal(dept["description"])))

        # Link institution -> department
        g.add((inst_uri, MOWL.h_hasDepartment, dept_uri))

    # Map faculty names -> URIs for linking
    faculty_uri_map = {}

    # 3. FACULTY
    for fac in data["faculty"]:
        uri_frag = sanitize_uri(fac["name"])
        fac_uri = IIITH[f"Faculty_{uri_frag}"]
        faculty_uri_map[fac["name"]] = fac_uri

        g.add((fac_uri, RDF.type, MOWL.h_Faculty))
        g.add((fac_uri, RDF.type, OWL.NamedIndividual))
        g.add((fac_uri, RDFS.label, Literal(fac["name"])))
        g.add((fac_uri, MOWL.h_facultyName, Literal(fac["name"])))
        g.add((fac_uri, MOWL.h_designation, Literal(fac.get("designation", ""))))

        if fac.get("email"):
            g.add((fac_uri, MOWL.h_email, Literal(fac["email"])))
        if fac.get("research_areas"):
            g.add((fac_uri, MOWL.h_researchAreas, Literal(fac["research_areas"])))
        if fac.get("profile_url"):
            g.add((fac_uri, MOWL.h_profileURL, Literal(fac["profile_url"], datatype=XSD.anyURI)))

        # Link to department
        dept_name = fac.get("department", "")
        if dept_name in dept_uri_map:
            g.add((fac_uri, MOWL.h_belongsToDepartment, dept_uri_map[dept_name]))

        # Link institution -> faculty
        g.add((inst_uri, MOWL.h_hasFaculty, fac_uri))

    # Link department heads
    for dept in data["departments"]:
        if dept.get("head") and dept["head"] in faculty_uri_map:
            dept_uri = dept_uri_map[dept["name"]]
            g.add((dept_uri, MOWL.h_headedBy, faculty_uri_map[dept["head"]]))

    # Link director
    director_name = inst["director"]
    if director_name in faculty_uri_map:
        g.add((inst_uri, MOWL.h_directorOf, faculty_uri_map[director_name]))

    # 4. PROGRAMS
    for prog in data["programs"]:
        uri_frag = sanitize_uri(prog["name"])
        prog_uri = IIITH[f"Program_{uri_frag}"]

        g.add((prog_uri, RDF.type, MOWL.h_Program))
        g.add((prog_uri, RDF.type, OWL.NamedIndividual))
        g.add((prog_uri, RDFS.label, Literal(prog["name"])))
        g.add((prog_uri, MOWL.h_programName, Literal(prog["name"])))
        g.add((prog_uri, MOWL.h_programLevel, Literal(prog["level"])))
        g.add((prog_uri, MOWL.h_programDuration, Literal(prog["duration"])))
        g.add((prog_uri, MOWL.h_programType, Literal(prog["type"])))

        # Link to department
        dept_name = prog.get("department", "")
        if dept_name in dept_uri_map:
            g.add((prog_uri, MOWL.h_offeredByDepartment, dept_uri_map[dept_name]))

        # Link institution -> program
        g.add((inst_uri, MOWL.h_hasProgram, prog_uri))

    # 5. COURSES
    for course in data["courses"]:
        uri_frag = sanitize_uri(course["code"] + "_" + course["name"])
        course_uri = IIITH[f"Course_{uri_frag}"]

        g.add((course_uri, RDF.type, MOWL.h_Course))
        g.add((course_uri, RDF.type, OWL.NamedIndividual))
        g.add((course_uri, RDFS.label, Literal(f"{course['code']} - {course['name']}")))
        g.add((course_uri, MOWL.h_courseCode, Literal(course["code"])))
        g.add((course_uri, MOWL.h_courseName, Literal(course["name"])))
        g.add((course_uri, MOWL.h_credits, Literal(course["credits"], datatype=XSD.integer)))
        g.add((course_uri, MOWL.h_courseLevel, Literal(course["level"])))
        g.add((course_uri, MOWL.h_courseType, Literal(course["type"])))

        # Link to department
        dept_name = course.get("department", "")
        if dept_name in dept_uri_map:
            g.add((course_uri, MOWL.h_taughtInDepartment, dept_uri_map[dept_name]))
            g.add((dept_uri_map[dept_name], MOWL.h_hasCourse, course_uri))

    # 6. RESEARCH CENTRES
    for centre in data["research_centres"]:
        uri_frag = sanitize_uri(centre["abbreviation"] if centre["abbreviation"] else centre["name"])
        centre_uri = IIITH[f"Centre_{uri_frag}"]

        g.add((centre_uri, RDF.type, MOWL.h_ResearchCentre))
        g.add((centre_uri, RDF.type, OWL.NamedIndividual))
        g.add((centre_uri, RDFS.label, Literal(centre["name"])))
        g.add((centre_uri, MOWL.h_centreName, Literal(centre["name"])))
        g.add((centre_uri, MOWL.h_centreAbbreviation, Literal(centre["abbreviation"])))
        g.add((centre_uri, MOWL.h_researchFocus, Literal(centre["focus"])))
        g.add((centre_uri, MOWL.h_centreURL, Literal(centre["url"], datatype=XSD.anyURI)))

        # Link head
        if centre.get("head") and centre["head"] in faculty_uri_map:
            g.add((centre_uri, MOWL.h_directedBy, faculty_uri_map[centre["head"]]))

        # Link institution -> research centre
        g.add((inst_uri, MOWL.h_hasResearchCentre, centre_uri))

    # 7. EVENTS & FACILITIES
    for item in data["events_facilities"]:
        uri_frag = sanitize_uri(item["name"])
        item_type = item.get("type", "")

        # Decide if this is an Event or Facility based on type
        if any(kw in item_type.lower() for kw in ["building", "library", "facility", "incubator", "health", "sports"]):
            item_uri = IIITH[f"Facility_{uri_frag}"]
            g.add((item_uri, RDF.type, MOWL.h_Facility))
            g.add((inst_uri, MOWL.h_hasFacility, item_uri))
        else:
            item_uri = IIITH[f"Event_{uri_frag}"]
            g.add((item_uri, RDF.type, MOWL.h_Event))
            g.add((inst_uri, MOWL.h_hasEvent, item_uri))

        g.add((item_uri, RDF.type, OWL.NamedIndividual))
        g.add((item_uri, RDFS.label, Literal(item["name"])))
        g.add((item_uri, MOWL.h_eventName, Literal(item["name"])))
        g.add((item_uri, MOWL.h_eventType, Literal(item_type)))
        g.add((item_uri, MOWL.h_description, Literal(item["description"])))
        if item.get("frequency"):
            g.add((item_uri, MOWL.h_frequency, Literal(item["frequency"])))

    return g


def main():
    # Load scraped data
    print("Loading scraped data from iiith_data.json ...")
    with open("iiith_data.json", "r") as f:
        data = json.load(f)

    print("Building OWL ontology ...")
    g = build_ontology(data)

    # Count triples
    num_triples = len(g)
    print(f"Total RDF triples: {num_triples}")

    # Serialize as RDF/XML (.owl format)
    output_file = "iiith.owl"
    g.serialize(destination=output_file, format="xml")
    print(f"\nOWL file saved: {output_file}")
    print(f"You can open this file in Protégé to view the ontology.")

    # Also save as Turtle for easier human reading
    turtle_file = "iiith.ttl"
    g.serialize(destination=turtle_file, format="turtle")
    print(f"Turtle file saved: {turtle_file} (for easy reading)")

    # Print summary
    print(f"\n{'='*60}")
    print("SUMMARY")
    print(f"{'='*60}")
    print(f"  Institution:       1")
    print(f"  Departments:       {len(data['departments'])}")
    print(f"  Faculty Members:   {len(data['faculty'])}")
    print(f"  Programs:          {len(data['programs'])}")
    print(f"  Courses:           {len(data['courses'])}")
    print(f"  Research Centres:  {len(data['research_centres'])}")
    print(f"  Events/Facilities: {len(data['events_facilities'])}")
    total_individuals = (1 + len(data['departments']) + len(data['faculty'])
                         + len(data['programs']) + len(data['courses'])
                         + len(data['research_centres']) + len(data['events_facilities']))
    print(f"  TOTAL INDIVIDUALS: {total_individuals}")
    print(f"  TOTAL TRIPLES:     {num_triples}")
    print(f"{'='*60}")


if __name__ == "__main__":
    main()
