#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TODO: Add description

__author__ = 'Tushar Saxena'
__email__ = 'saxent@amazon.com'
"""

# Imports ---------------------------------------------------------------------
import datetime
import json
from pprint import pprint

from dateutil.relativedelta import relativedelta

# Globals ---------------------------------------------------------------------
DEBUG_ENABLED = True

# ---------------------------------
def DEBUG(*args, **kwargs):
	# ---------------------------------
	debug_string = ''
	for arg in args:
		debug_string += unicode(arg) + ' '
	if DEBUG_ENABLED:
		print debug_string

# ---------------------------------
def PPRINT(*args, **kwargs):
	# ---------------------------------
	debug_string = ''
	for arg in args:
		debug_string += unicode(arg) + ' '
	if DEBUG_ENABLED:
		pprint(args)

# ---------------------------------
def to_date(date_string, date_format):
	# ---------------------------------
	return datetime.datetime.strptime(date_string, date_format).date()

# ---------------------------------
def to_timestamp(timestamp_string, timestamp_format):
	# ---------------------------------
	return datetime.datetime.strptime(timestamp_string, timestamp_format)

# ---------------------------------
def timedelta(to_epoch, from_epoch):
	# ---------------------------------
	return (to_epoch - from_epoch).days

# ---------------------------------
def days_to_ymd(days):
	# ---------------------------------
	now = datetime.datetime.now()
	timedelta = datetime.timedelta(days=days)
	five_hundred_days_ago = now - timedelta
	relative_delta = relativedelta(now, five_hundred_days_ago)
	return '%dy %dm %dd' % (relative_delta.years, relative_delta.months, relative_delta.days)

# ---------------------------------
def seconds_to_hhmmss(seconds):
	# -------------------------------------
	m, s = divmod(seconds, 60)
	h, m = divmod(m, 60)
	elapsed_time = '%02d:%02d:%02d' % (h, m, s)

	return elapsed_time

# ---------------------------------
def json_serial(obj):
	# -------------------------------------
	if isinstance(obj, (datetime.datetime, datetime.date)):
		serial = obj.isoformat()
		return serial
	raise TypeError("Type %s not serializable" % type(obj))

# ---------------------------------
def extract_id_from_kerberos(kerberos_string):
	# ---------------------------------
	if kerberos_string is None:
		return ''
	split_string_kerberos = kerberos_string.split(':')
	if len(split_string_kerberos) > 0:
		split_string_at = split_string_kerberos[-1].split('@')
		if len(split_string_at) > 0:
			return split_string_at[0]
		else:
			return kerberos_string
	else:
		return kerberos_string

# ---------------------------------
def merge_dicts(*dict_args):
	# ---------------------------------
	result = {}
	for dictionary in dict_args:
		result.update(dictionary)
	return result

# ---------------------------------
def get_latest_sim_alias(aliases):
	# ---------------------------------
	# Get latest node alias
	precedence = None
	alias = None
	for alias_entry in aliases:
		if precedence is None or alias_entry['precedence'] > precedence:
			precedence = alias_entry['precedence']
			alias = alias_entry['id']
	return alias

# ---------------------------------
def load_json(filename):
	# ---------------------------------
	json_dictionary = None
	with open(filename, "r") as infile:
		json_dictionary = json.load(infile)
	return json_dictionary
