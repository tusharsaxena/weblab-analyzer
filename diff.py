# BeautifulSoup
# - https://www.crummy.com/software/BeautifulSoup/bs4/doc/
# Levenshtein
# - This library uses Levenshtein algorithm it computes the minimum number of edits needed to transform one string into the other
# - http://en.wikipedia.org/wiki/Levenshtein_distance
# - http://www.coli.uni-saarland.de/courses/LT1/2011/slides/Python-Levenshtein.html

# TODO: C missing and T1 missing

# -----------------------------------------------------------------------------
# Imports
# -----------------------------------------------------------------------------

from bs4 import BeautifulSoup, Comment
import json, os, datetime, re, sys
import Levenshtein

# -----------------------------------------------------------------------------
# Globals
# -----------------------------------------------------------------------------

base_html_file_path = 'data/html'
base_html_file_suffix = '.html'
base_json_file_path = 'data/json'
file_ingore_list = ['.DS_Store', 'B075QNGDZL.html']
datetimestamp = datetime.datetime.strftime(datetime.datetime.now(), '%Y%m%d.%H%M%S')
regex_sub_list = [
	r'\"requestId\"\s*\:\s*\".*\"',
	r'value\s*\=\s*\".*\"',
	r'\"oid\"\s*\:\s*\".*\"',
	r'\"sessionId\"\s*\:\s*\".*\"',
	r'data\-arid\s*\=\s*\".*\"',
	r'prid\s*\=\s*.*\;',
	r'arid\s*\=\s*.*\;',
	r'pj\s*\=\s*.*\;',
	r'ar\-sid\s*\=\s*.*\;',
	r'\"aPageStart\"\s*\:\s*\".*\"',
	r'\"adStartTime\"\s*\:\s*\".*\"',
	r'qualifier\s*\=\s*.*\\&',
	r'\"nsPrefix\"\s*\:\s*\".*\"',
	r'PREFIX\s*\=\s*.*\\&',
	r'\"trigger\"\s*\:\s*\".*\"',
	r'pl\s*\=\s*.*\\&',
	# r'id\s*\=\s*.*\\&',
	# r'id\s*\=\s*\".*\"',
]

# Extract script and style tags
# for script in soup(["script", "style"]):
# 	script.extract()  # rip it out

# Extract comments
# for element in soup(text=lambda text: isinstance(text, Comment)):
# 	element.extract()

# -----------------------------------------------------------------------------
def build_feature_dictionary(asin, weblab, treatment):
	# -----------------------------------------------------------------------------
	if asin not in feature_dictionary: feature_dictionary[asin] = dict()

	filename = '%s/%s.%s:%s%s' % (base_html_file_path, asin, weblab, treatment, base_html_file_suffix)
	content = open(filename, 'r')
	soup = BeautifulSoup(content, 'lxml')  # 'html.parser'

	for element in soup.find_all('div', class_="feature"):
		feature_name = str(element['data-feature-name'])
		feature_content = " ".join(str(element).split())
		for regex in regex_sub_list:
			feature_content = re.sub(regex, '', feature_content);

		if feature_name not in feature_dictionary[asin]: feature_dictionary[asin][feature_name] = dict()
		if weblab not in feature_dictionary[asin][feature_name]: feature_dictionary[asin][feature_name][weblab] = dict()
		if 'data' not in feature_dictionary[asin][feature_name][weblab]: feature_dictionary[asin][feature_name][weblab]['data'] = dict()
		feature_dictionary[asin][feature_name][weblab]['data'][treatment] = feature_content

# -----------------------------------------------------------------------------
def compute_diffs():
	# -----------------------------------------------------------------------------
	for asin in feature_dictionary.keys():
		for feature_name in feature_dictionary[asin].keys():
			for weblab in feature_dictionary[asin][feature_name].keys():
				# C Missing == new feature div in T1?
				if 'C' not in feature_dictionary[asin][feature_name][weblab]['data']:
					print 'C missing for', asin, feature_name, weblab
				# T1 Missing == removed feature div in T1?
				elif 'T1' not in feature_dictionary[asin][feature_name][weblab]['data']:
					print 'T1 missing for', asin, feature_name, weblab
				else:
					control = feature_dictionary[asin][feature_name][weblab]['data']['C']
					treatment = feature_dictionary[asin][feature_name][weblab]['data']['T1']
					if control != treatment:
						if 'metrics' not in feature_dictionary[asin][feature_name][weblab]: feature_dictionary[asin][feature_name][weblab]['metrics'] = dict()
						string_diff_length = abs(len(control) - len(treatment))
						levenshtein_ratio = round((1.0 - Levenshtein.ratio(control, treatment)) * 100.0, 2)
						levenshtein_distance = Levenshtein.distance(control, treatment)
						feature_dictionary[asin][feature_name][weblab]['metrics']['length'] = string_diff_length
						feature_dictionary[asin][feature_name][weblab]['metrics']['distance'] = levenshtein_distance
						feature_dictionary[asin][feature_name][weblab]['metrics']['ratio'] = levenshtein_ratio
						print asin, feature_name, weblab, string_diff_length, levenshtein_distance, '%.2f' % (levenshtein_ratio)
					# else:
					# 	feature_dictionary[asin][feature_name][weblab]['metrics']['length'] = 0
					# 	feature_dictionary[asin][feature_name][weblab]['metrics']['distance'] = 0
					# 	feature_dictionary[asin][feature_name][weblab]['metrics']['ratio'] = 0.0

# -----------------------------------------------------------------------------
def write_feature_dictionary_to_file():
	# -----------------------------------------------------------------------------
	# Create output directory
	base_pathname = 'data/json'
	# os.makedirs(base_pathname)
	base_filename = '%s.json' % datetimestamp
	output_json_filename = os.path.abspath(os.path.join(base_pathname, base_filename))
	with open(output_json_filename, 'w') as outfile:
		json.dump(feature_dictionary, outfile, sort_keys=True, indent=4)

	message = 'Wrote feature dictionary to file [%s]' % output_json_filename
	print message

# -----------------------------------------------------------------------------
# Main
# -----------------------------------------------------------------------------

feature_dictionary = dict()

for counter, file in enumerate(os.listdir(base_html_file_path)):
	if file in file_ingore_list:
		pass
	else:
		if len(sys.argv) == 2 and counter > int(sys.argv[1]): break
		asin, weblab_treatment, suffix = file.split('.')
		weblab, treatment = weblab_treatment.split(':')
		print counter, asin, weblab, treatment
		build_feature_dictionary(asin, weblab, treatment)

# Compute diffs in features
compute_diffs()

# Write feature dictionary to file
write_feature_dictionary_to_file()
