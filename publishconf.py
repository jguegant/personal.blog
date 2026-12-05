#!/usr/bin/env python
# -*- coding: utf-8 -*- #

# This file is only used if you use `make publish` or
# explicitly specify it as your config file.

import os
import sys
sys.path.append(os.curdir)
from pelicanconf import *

SITEURL = 'https://jguegant.github.io/blogs/personal'
SITELOGO = SITEURL + '/images/myself.png'
RELATIVE_URLS = False

FEED_ALL_ATOM = 'feeds/all.atom.xml'
CATEGORY_FEED_ATOM = 'feeds/{slug}.atom.xml'

DELETE_OUTPUT_DIRECTORY = True

# Following items are often useful when publishing

#DISQUS_SITENAME = ""
#GOOGLE_ANALYTICS = ""

# Update menu url.
MENUITEMS = (('Archives', SITEURL + '/archives.html'),
             ('Categories', SITEURL + '/categories.html'),
             ('Tags', SITEURL + '/tags.html'),
             ('Technical/Professional Blog', 'https://jguegant.github.io/blogs/tech/'),)

LINKS = (
#            ('Technical/Professional Blog', 'http://jguegant.github.io/blogs/tech/'),
        )

GOOGLE_ANALYTICS = 'UA-68827527-1'
DISQUS_SITENAME = 'jeanguegantswebsite'