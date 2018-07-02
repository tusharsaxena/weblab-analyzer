#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Class to handle reading/writing/getting/setting from json configuration file

__author__ = 'aDd1kTeD2Ka0s'
__email__ = 'add1kted2ka0s@gmail.com'
"""

# Imports ---------------------------------------------------------------------
import inspect
import json
import os
from exceptionmanager import log_exception

# -------------------------------------
def check_if_loaded(func):
	# ---------------------------------
	# Decorator to check if config file was successfully loaded
	# Use __before__ @log_exception
	def wrapper(self, *args, **kwargs):
		return func(self, *args, **kwargs) if self.is_loaded() else None

	return wrapper

# -----------------------------------------------------------------------------
class ConfigManager:
	# -------------------------------------------------------------------------
	# Protected variables
	_logger = None
	# Private variables
	__DEFAULT_CONFIG_FILENAME = 'config/config.json'
	__KEY_DELIMITER = '.'
	__loaded = None
	__config = None
	__config_filename = None

	# ---------------------------------
	@log_exception
	def __init__(self, logger=None, config_filename=None):
		# -----------------------------
		# Set logger
		self._logger = logger

		# Set config file name
		if config_filename:
			self.__config_filename = config_filename
		else:
			self.__config_filename = self.__DEFAULT_CONFIG_FILENAME

		# Read from config file
		self.__read_from_file__()

	# ---------------------------------
	@log_exception
	def __del__(self):
		# -----------------------------
		# Write to config file
		self.save()

	# ---------------------------------
	@log_exception
	def __read_from_file__(self):
		# -----------------------------
		# Init
		self.__loaded = False
		# Check if file exists
		if os.path.exists(self.__config_filename):
			# File exists
			with open(self.__config_filename) as json_data_file:
				self.__config = dict()
				# Load JSON into dictionary
				config_obj = json.load(json_data_file)
				# Recursive parse through dictionary
				self.__parse_dict_for_read__(config_obj, '')
				self.__loaded = True
		else:
			# File does not exist
			message = 'File does not exist: %s' % self.__config_filename
			self._logger.critical(message=message, app_name=os.path.basename(inspect.stack()[0][1]), module_name=inspect.stack()[0][3])
			self.__loaded = False

	# ---------------------------------
	@log_exception
	def __parse_dict_for_read__(self, config_obj, parent_key):
		# -----------------------------
		# Loop through k,v pairs
		for k, v in config_obj.iteritems():
			# Build current key based on parent key
			current_key = parent_key + self.__KEY_DELIMITER + k if parent_key else k
			if type(v) == dict:
				# Dictionary - recurse
				self.__parse_dict_for_read__(config_obj[k], current_key)
			else:
				# Not dictionary - push onto config dictionary
				self.__config[current_key] = v

	# ---------------------------------
	@log_exception
	def __write_to_file__(self):
		# -----------------------------
		# Build JSON Object
		config_obj = dict()
		for k, v in self.__config.items():
			keys = k.split(self.__KEY_DELIMITER)
			self.__parse_dict_for_write__(config_obj, keys, v)
		# Write JSON Object to config file
		with open(self.__config_filename, 'w') as config_file_obj:
			json.dump(config_obj, config_file_obj, sort_keys=True, indent=4)

	# ---------------------------------
	@log_exception
	def __parse_dict_for_write__(self, config_obj, keys, value):
		# -----------------------------
		if len(keys) == 0:
			# End of recursion
			return None
		else:
			# Pop out the first key
			key = keys.pop(0)
			if type(config_obj) == dict:
				# Add new empty sub-dictionary, if it doesn't exist
				if key not in config_obj: config_obj[key] = dict()
				# Recurse through rest of keys, and set current key to value if ends successfully
				if self.__parse_dict_for_write__(config_obj[key], keys, value) is None: config_obj[key] = value
			else:
				# Integrity failure, trying to overwrite an existing key
				message = 'Integrity failure, trying to overwrite an existing value with a new key/value : (%s, %s=%s)' % (config_obj, key, value)
				self._logger.warning(message=message, app_name=os.path.basename(inspect.stack()[0][1]), module_name=inspect.stack()[0][3])
			return config_obj

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def get(self, key):
		# -----------------------------
		return self.__config[key] if key in self.__config else None

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def set(self, key, value):
		# -----------------------------
		# TODO: Do some validations here (integrity checks)
		self.__config[key] = value

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def dump_dictionary(self):
		# -----------------------------
		return self.__config

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def dump(self):
		# -----------------------------
		return json.dumps(self.__config)

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def pprint(self):
		# -----------------------------
		return json.dumps(self.__config, indent=4)

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def reload(self):
		# -----------------------------
		return self.__read_from_file__()

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def save(self):
		# -----------------------------
		return self.__write_to_file__()

	# ---------------------------------
	@check_if_loaded
	@log_exception
	def change_filename(self):
		# -----------------------------
		# TODO: Add this functionality
		pass

	# ---------------------------------
	@log_exception
	def is_loaded(self):
		# -----------------------------
		return self.__loaded
