# import difflib
# print difflib.SequenceMatcher(None, 'hello world', 'hello').ratio()
#
# import Levenshtein
# print Levenshtein.ratio('hello world', 'hello')
# print Levenshtein.distance('hello world', 'hello')
# print Levenshtein.jaro('hello world', 'hello')
import os

for file in os.listdir("data/html"):
	if file == '.DS_Store':
		pass
	else:
		asin, weblab_treatment, suffix = file.split('.')
		weblab, treatment = weblab_treatment.split(':')
		print asin, weblab, treatment
