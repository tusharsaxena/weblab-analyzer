#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
TODO: Add description

__author__ = 'Tushar Saxena'
__email__ = 'saxent@amazon.com'
"""

# Imports ---------------------------------------------------------------------
import inspect
import requests
import time
from requests_kerberos import HTTPKerberosAuth, OPTIONAL, DISABLED
from bs4 import BeautifulSoup
from exceptionmanager import *
from contentcacher import ContentCacher

# Globals ---------------------------------------------------------------------
STATUS_CODE_200 = 200
VALID_RESPONSE_STATUS_CODES = [STATUS_CODE_200]
BS4_PARSER = 'html5lib'  # [html.parser|lxml|html5lib]
MODE_GET = 'GET'
MODE_POST = 'POST'

# -----------------------------------------------------------------------------
class ContentGrabber:
	# -------------------------------------------------------------------------
	# Protected
	_logger = None
	_config = None
	# Private
	__content_cacher = None
	__kerberos_auth = None

	# ---------------------------------
	@log_exception
	def __init__(self, logger, config=None, cache_ttl=None, cache_dir=None):
		# -----------------------------
		self._logger = logger
		self._config = config
		print 'cache_ttl', cache_ttl
		self.__content_cacher = ContentCacher(logger=self._logger, config=self._config, cache_ttl=cache_ttl, cache_dir=cache_dir)
		self.__kerberos_auth = HTTPKerberosAuth(mutual_authentication=DISABLED)

	# ---------------------------------
	@log_exception
	def get(self, url=None, mode=MODE_GET, payload=None, parse_html=False):
		# -----------------------------
		# Init
		return_content = None
		if payload is None:
			payload = dict()

		if url:
			# Make Request
			return_value = self.__make_request(url, mode, payload)
			if return_value:
				status_code = return_value[0]
				content = return_value[1]
			else:
				status_code = 0
				content = None

			# Make Soup
			if parse_html and content and status_code and status_code in VALID_RESPONSE_STATUS_CODES:
				return_content = self.__make_soup(url, content)
			else:
				return_content = content

		# Return
		return return_content

	# ---------------------------------
	@log_exception
	def __make_request(self, url, mode, payload):
		# -----------------------------
		# Init
		request = None

		# Read cache
		start_time = time.time()
		cache = self.__content_cacher.get(url)
		if cache:
			# Cache hit
			status_code = STATUS_CODE_200
			content = cache
		else:
			# Cache miss
			if mode == MODE_GET:
				request = requests.get(url, data=payload, auth=self.__kerberos_auth)
			elif mode == MODE_POST:
				request = requests.post(url, data=payload, auth=self.__kerberos_auth)
			status_code = request.status_code if request else 0
			content = request.text if request else None
			if content:
				self.__content_cacher.put(url=url, content=content)

		content_length = len(content) if content else 0
		end_time = time.time()

		message = 'url=%s | response_code=%d | content_length=%d | time=%.5f' % (url, status_code, content_length, (end_time - start_time))
		self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])

		return status_code, content

	# ---------------------------------
	@log_exception
	def __make_soup(self, url, content):
		# -----------------------------
		# Make soup
		start_time = time.time()
		soup = BeautifulSoup(content, BS4_PARSER)
		end_time = time.time()

		# Print log
		message = 'url=%s | time=%.5f' % (url, (end_time - start_time))
		self._logger.debug(message=message, app_name=self.__class__.__name__, module_name=inspect.stack()[0][3])

		return soup
