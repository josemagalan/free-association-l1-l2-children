GENERAL INFORMATION
-------------------

1. Title of dataset

Free word association responses in Spanish (L1) and English (L2) from Spanish
primary-school children

2. Authors

Name: María Paz Suárez-Coalla
Institution: Language Psychology Laboratory, Department of Psychology,
University of Oviedo, Oviedo, Spain
Email: suarezpaz@uniovi.es
ORCID: https://orcid.org/0000-0001-9772-2680

Name: Uxue Pérez-Litago
Institution: Language Psychology Laboratory, Department of Psychology,
University of Oviedo, Oviedo, Spain
Email: perezuxue@uniovi.es
ORCID: https://orcid.org/0000-0002-8317-8159

Name: Lucía García Castro
Institution: University of Oviedo, Oviedo, Spain

Name: Cristina Esteban Saster
Institution: Department of Organization Engineering, University of Burgos,
Burgos, Spain
Email: ces1006@alu.ubu.es
ORCID: https://orcid.org/0009-0000-8750-2043

Name: José Manuel Galán
Institution: Department of Organization Engineering, University of Burgos,
Burgos, Spain
Email: jmgalan@ubu.es
ORCID: https://orcid.org/0000-0003-3360-7602

3. Dataset description

This dataset contains the primary written word-association responses used in
the analyses of the related article. The participants were 58 Spanish-L1
primary-school pupils in Grades 4-6 learning English as a foreign language.
The cues were 95 Spanish-English translation pairs (33 verbs, 33 nouns and 29
adjectives by intended part of speech) divided into two lists of 46 and 49
pairs. Each child answered one list in Spanish (L1) and the other list in
English (L2), with the list-language assignment counterbalanced across
children, and wrote up to two associations to each cue.

The dataset contains 5,510 participant-cue trials (2,758 in Spanish and 2,752
in English) and 8,267 written responses (5,350 in Spanish and 2,917 in
English). The order of the two response slots is retained within each trial.
Original participant codes and the mapping between those codes and the neutral
identifiers in this dataset are not deposited.

4. Keywords

word association; free association; child EFL learners; lexical-semantic
access; bilingual lexical processing; Spanish; English; primary education

5. Funding

Spanish Ministry of Science, Innovation and Universities, predoctoral grant
FPU21/02740.

6. Geographic location of data collection

A primary school in northern Spain. The school and city are not identified in
the public dataset.


ACCESS INFORMATION
------------------

1. Licence

Creative Commons Attribution 4.0 International (CC BY 4.0):
https://creativecommons.org/licenses/by/4.0/

2. Dataset DOI

To be assigned by RIUBU.

3. Related publication

Manuscript in preparation.


METHODOLOGICAL INFORMATION
--------------------------

1. Participants

The dataset comprises 58 pupils from one class per grade: Grade 4, n=18;
Grade 5, n=20; and Grade 6, n=20. Recorded sex was 29 boys and 29 girls. All
participants had Spanish as their dominant language and learned English as a
school subject. Two further records that shared the same original participant
code were excluded because their responses could not be attributed to a single
child.

2. Task and design

Each child wrote up to two associations to each written cue. Each child
answered one cue list in Spanish and the other list in English, so each
concept was answered in each language by different children: 28 children
answered list 1 in Spanish and list 2 in English, and 30 children did the
reverse. Responses were transcribed by the research team, retaining the
children's spelling. During transcription, responses judged to be non-existent
words were marked; this mark is retained in the response_1_nonword and
response_2_nonword fields.

3. Ethics

Guardians provided written consent, and the study procedure was approved by
the Research Ethics Committee of the Principality of Asturias.

4. Data structure

free_association.csv is the canonical data file. It has one row per
participant-cue trial and retains the two response slots in the order in which
they were recorded (response_1 and response_2). An empty cell means that no
response was written in that slot. In 3 trials only the second slot contains a
response; these are kept as recorded.

A separate response-level table is not included because it would contain no
new primary observations. It can be reconstructed from free_association.csv
by stacking response_1 and response_2 and keeping the slot number as the
response position.

cues.csv lists the 95 Spanish-English cue pairs. The concept_id field links
each trial in free_association.csv to its pair, so that responses to the
Spanish and English cues of the same concept can be compared.

Neutral participant identifiers (P01-P58) replace the original participant
codes. They were assigned at random within grade and do not correspond to any
other identifier. No re-identification key is included. Responses that were
names of private persons (54 responses) were replaced by [NAME]; names of
public figures, fictional characters, brands and places were kept. Apart from
removing leading and trailing spaces, responses are given as transcribed; a
few cells that the spreadsheet stored as clock times appear as hh:mm:ss.
Variable definitions and allowed values are provided in codebook.csv.

5. Software and formats

All files use UTF-8 encoding. The data and codebook are supplied as CSV files
and can be read with R, Python, LibreOffice, Microsoft Excel, or a text editor.
No specialist software is required.


FILE OVERVIEW
-------------

readme.txt
    Dataset documentation.

free_association.csv
    Primary data used in the article analyses: 5,510 rows and 13 columns, with
    one row per participant-cue trial.

cues.csv
    The 95 Spanish-English cue pairs: 95 rows and 5 columns.

codebook.csv
    Definitions, data types, allowed values, and units for the variables in
    free_association.csv and cues.csv.

checksums.txt
    SHA-256 checksums for verifying the integrity of the four files above.


VARIABLE SUMMARY
----------------

free_association.csv

trial_id
    Neutral unique trial identifier.

participant_id
    Neutral participant identifier.

grade
    Primary-school grade (4, 5, or 6).

sex
    Recorded sex (boy or girl).

language
    Language of the cue and of the requested responses (Spanish or English).

list
    Cue list (1 or 2).

concept_id
    Identifier of the Spanish-English cue pair (links to cues.csv).

cue
    Cue word as presented.

response_count
    Number of non-empty responses in the trial (0, 1, or 2).

response_1, response_2
    First and second response slots as transcribed; empty if no response.

response_1_nonword, response_2_nonword
    TRUE if the transcribers marked the response as a non-existent word;
    empty if the slot is empty.

cues.csv

concept_id
    Identifier of the Spanish-English cue pair.

list
    Cue list (1 or 2).

cue_spanish, cue_english
    Spanish and English cues as presented.

intended_pos
    Intended part of speech (verb, noun, or adjective).
