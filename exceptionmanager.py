#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Decorator to act as a global exception catcher for class methods. 
Requires self._logger for decorated class to be set to the the logger instance

__author__ = 'aDd1kTeD2Ka0s'
__email__ = 'add1kted2ka0s@gmail.com'
"""

import sys
import os
import traceback

# -------------------------------------
def log_exception(func):
	# -------------------------------------
	# Decorator to act as a global exception catcher
	def wrapper(self, *args, **kwargs):
		result = None
		try:
			# Execute wrapped function
			result = func(self, *args, **kwargs)
		except Exception, e:
			# Log function exception
			exc_type, exc_value, exc_traceback = sys.exc_info()
			tb_file, tb_line, tb_method, tb_code = traceback.extract_tb(exc_traceback)[1]
			tb_file = os.path.basename(tb_file)
			message = '%s : %s @ %s:%s:%s(): %s' % (exc_type.__name__, e, tb_file, tb_line, tb_method, tb_code)
			if self._logger:
				self._logger.critical(message=message, app_name=tb_file, module_name=tb_method)
			else:
				print message
		finally:
			return result

	return wrapper
