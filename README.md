<!--
SPDX-FileCopyrightText: 2024 CERN.
SPDX-License-Identifier: MIT
-->

# invenio-jobs

[![CI](https://github.com/inveniosoftware/invenio-jobs/workflows/CI/badge.svg)](https://github.com/inveniosoftware/invenio-jobs/actions?query=workflow%3ACI)
[![Release](https://img.shields.io/github/tag/inveniosoftware/invenio-jobs.svg)](https://github.com/inveniosoftware/invenio-jobs/releases)
[![Downloads](https://img.shields.io/pypi/dm/invenio-jobs.svg)](https://pypi.python.org/pypi/invenio-jobs)
[![License](https://img.shields.io/github/license/inveniosoftware/invenio-jobs.svg)](https://github.com/inveniosoftware/invenio-jobs/blob/master/LICENSE)

InvenioRDM module for jobs management.

## Usage

This module adds a custom scheduler to schedule jobs that exist in the local database.

Interval schedules require a positive total duration. For example, `{"type": "interval", "minutes": 15}` runs a job every 15 minutes. Omitted units count as zero.

To use this scheduler, the following command can be run locally:

```console
$ celery -A invenio_app.celery beat -l ERROR --scheduler invenio_jobs.services.scheduler:RunScheduler -s /var/run/celery-schedule --pidfile /var/run/celerybeat.pid
```

## More Help

Further documentation is available on
https://inveniordm.docs.cern.ch
