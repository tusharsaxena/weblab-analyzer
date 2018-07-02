#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
(Slightly) customized wrapper around Python's logging library

__author__ = 'aDd1kTeD2Ka0s'
__email__ = 'add1kted2ka0s@gmail.com'
"""

# Imports ---------------------------------------------------------------------
import logging
import os

# -----------------------------------------------------------------------------
class LogManager:
	# -------------------------------------------------------------------------
	__DEFAULT_LOG_FILENAME = 'logs/log.log'
	__logger = None

	# ---------------------------------
	def __init__(self, log_filename=__DEFAULT_LOG_FILENAME):
		# -----------------------------
		# Check if log_dir exists
		if not os.path.exists(os.path.dirname(os.path.abspath(log_filename))):
			os.makedirs(os.path.dirname(os.path.abspath(log_filename)))

		# Create a new logging instance
		self.__logger = logging.getLogger(log_filename)
		self.__logger.setLevel(logging.DEBUG)

		# Create handlers
		# --- File handler
		handler_file = logging.FileHandler(log_filename)
		handler_file.setLevel(logging.DEBUG)
		# --- Console handler
		handler_console = logging.StreamHandler()
		handler_console.setLevel(logging.INFO)

		# Create formatters
		formatter_file = logging.Formatter(fmt='[%(asctime)10s] [%(levelname)-8s] [%(app_name)-30s] [%(module_name)-40s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
		formatter_console = logging.Formatter(fmt='[%(asctime)10s] [%(levelname)-8s] [%(app_name)-30s] [%(module_name)-40s] %(message)s', datefmt='%Y-%m-%d %H:%M:%S')
		# formatter_console = logging.Formatter('%(message)s')

		# Add formatters to handlers
		handler_file.setFormatter(formatter_file)
		handler_console.setFormatter(formatter_console)

		# Add the handlers to logger
		self.__logger.addHandler(handler_console)
		self.__logger.addHandler(handler_file)

	# ---------------------------------
	def __del__(self):
		# -----------------------------
		logging.shutdown()

	# ---------------------------------
	def debug(self, message, app_name=None, module_name=None):
		# -----------------------------
		self.log(message=message, level=logging.DEBUG, app_name=app_name, module_name=module_name)

	# ---------------------------------
	def info(self, message, app_name=None, module_name=None):
		# -----------------------------
		self.log(message=message, level=logging.INFO, app_name=app_name, module_name=module_name)

	# ---------------------------------
	def warning(self, message, app_name=None, module_name=None):
		# -----------------------------
		self.log(message=message, level=logging.WARNING, app_name=app_name, module_name=module_name)

	# ---------------------------------
	def error(self, message, app_name=None, module_name=None):
		# -----------------------------
		self.log(message=message, level=logging.ERROR, app_name=app_name, module_name=module_name)

	# ---------------------------------
	def critical(self, message, app_name=None, module_name=None):
		# -----------------------------
		self.log(message=message, level=logging.CRITICAL, app_name=app_name, module_name=module_name)

	# ---------------------------------
	def log(self, message, level=logging.DEBUG, app_name=None, module_name=None):
		# -----------------------------
		extra = dict()
		extra['app_name'] = app_name[:30] if app_name else ''
		extra['module_name'] = module_name[:40] if module_name else ''
		self.__logger.log(level=level, msg=message, extra=extra)
