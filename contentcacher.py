#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TODO: Add description

__author__ = 'Tushar Saxena'
__email__ = 'saxent@amazon.com'
"""

# Imports ---------------------------------------------------------------------
import glob
import gzip
import hashlib
import inspect
import os
import time
from exceptionmanager import *

# Globals ---------------------------------------------------------------------
DEFAULT_CACHE_DIR = 'cache'
DEFAULT_CACHE_TTL = 86400  # 1 day
DEFAULT_CACHE_CLEANUP = True

# -----------------------------------------------------------------------------
class ContentCacher:
	# -------------------------------------------------------------------------
	# Protected
	_logger = None
	_config = None
	# Private
	__cache_dir = None
	__cache_ttl = None
	__cache_cleanup = None

	# ---------------------------------
	@log_exception
	def __init__(self, logger, config=None, cache_dir=DEFAULT_CACHE_DIR, cache_ttl=DEFAULT_CACHE_TTL, cache_cleanup=DEFAULT_CACHE_CLEANUP):
		# -----------------------------
		self._logger = logger
		self._config = config
		self.__cache_dir = cache_dir
		self.__cache_ttl = cache_ttl
		self.__cache_cleanup = cache_cleanup
		self.__create_cache_dir()

		if self.__cache_ttl is None:
			self.__cache_ttl = DEFAULT_CACHE_TTL

	# ---------------------------------
	@log_exception
	def __del__(self):
		# ---------------------------------
		if self.__cache_cleanup:
			self.__cleanup_cache()

	# ---------------------------------
	@log_exception
	def __create_cache_dir(self):
		# -----------------------------
		if not os.path.exists(self.__cache_dir):
			os.makedirs(self.__cache_dir)
			message = 'Creating cache directory: %s' % (self.__cache_dir)
			self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])

	# ---------------------------------
	@log_exception
	def __build_url_hash(self, url):
		# -----------------------------
		return hashlib.sha224(url).hexdigest()

	# ---------------------------------
	@log_exception
	def __get_cache(self, url):
		# -----------------------------
		# Init
		cache_file_name = None
		cache_file_timestamp = 0
		cache_content = None
		url_hash = self.__build_url_hash(url)
		wildcard_pattern = '%s/%s.*.cache' % (self.__cache_dir, url_hash)

		# Loop through directory
		for cache_file_entry in glob.iglob(wildcard_pattern):
			timestamp = int(cache_file_entry.split('.')[1])
			if time.time() - timestamp < self.__cache_ttl and timestamp > cache_file_timestamp:
				cache_file_name = cache_file_entry
				cache_file_timestamp = timestamp

		# Read cache contents
		if cache_file_name:
			with gzip.open(cache_file_name, 'rb') as f:
				cache_content = f.read()
			message = 'url=%s | status=CACHE_HIT | cache_filename=%s | content_length=%d' % (url, cache_file_name, len(cache_content))
			self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])
		else:
			message = 'url=%s | status=CACHE_MISS' % url
			self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])

		# Return
		return cache_content

	# ---------------------------------
	@log_exception
	def __put_cache(self, url, content):
		# -----------------------------
		# Build cache filename
		url_hash = self.__build_url_hash(url)
		timestamp = time.time()
		cache_file_name = os.path.join(self.__cache_dir, '%s.%d.cache' % (url_hash, timestamp))

		# Write to file
		with gzip.open(cache_file_name, 'wb') as f:
			f.write(unicode(content).encode('utf-8'))

		message = 'url=%s | cache_filename=%s | content_length=%d' % (url, cache_file_name, len(content))
		self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])

	# ---------------------------------
	@log_exception
	def __cleanup_cache(self):
		# -----------------------------
		# Init
		previous_file_name = ''
		wildcard_pattern = '%s/*.cache' % self.__cache_dir
		# Loop through cache directory
		for file_name in sorted(glob.glob(wildcard_pattern)):
			file_name_hash = file_name.split('.')[0]
			previous_file_name_hash = previous_file_name.split('.')[0] if previous_file_name else None
			if previous_file_name_hash is not None and previous_file_name_hash == file_name_hash:
				os.remove(previous_file_name)
				message = 'cache_filename=%s' % previous_file_name
				self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])
			previous_file_name = file_name

	# ---------------------------------
	@log_exception
	def get(self, url):
		# -----------------------------
		return self.__get_cache(url)

	# ---------------------------------
	@log_exception
	def put(self, url, content):
		# -----------------------------
		self.__put_cache(url, content)
