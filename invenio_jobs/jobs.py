# SPDX-FileCopyrightText: 2024-2026 CERN.
# SPDX-License-Identifier: MIT

"""Jobs module."""

from abc import ABC
from datetime import datetime, timezone

from invenio_i18n import gettext as _
from marshmallow import Schema, fields
from marshmallow_utils.fields import TZDateTime


class PredefinedArgsSchema(Schema):
    """Base schema of predefined task input arguments.

    Attributes:
        job_arg_schema (fields.String): A system hidden field that holds the name of
            this schema class. Required whenever at least one argument is needed.
        since (TZDateTime): A date-time field with UTC timezone and ISO format.
            It includes a description indicating that the field can be left
            empty to continue from the last successful run.
    """

    """Schema of task input arguments."""

    job_arg_schema = fields.String(
        metadata={"type": "hidden"},
        dump_default="PredefinedArgsSchema",
        load_default="PredefinedArgsSchema",
    )

    since = TZDateTime(
        timezone=timezone.utc,
        format="iso",
        metadata={
            "description": _(
                "YYYY-MM-DDThh:mm:ss+00:00 format (ISO 8601 in UTC). Leave empty to continue since last successful run."
            )
        },
        allow_none=True,
    )

    def __init__(self, *args, **kwargs):
        """Initialize schema and default job_arg_schema to the class name."""
        super().__init__(*args, **kwargs)
        field = self.fields.get("job_arg_schema")
        if field is not None:
            base_names = {cls.__name__ for cls in self.__class__.__mro__}
            if field.dump_default in base_names and field.load_default in base_names:
                schema_name = self.__class__.__name__
                field.dump_default = schema_name
                field.load_default = schema_name


class JobType(ABC):
    """Base class to define a job."""

    id = None
    title = None
    description = None

    task = None

    arguments_schema = PredefinedArgsSchema

    @classmethod
    def create(
        cls, job_cls_name, arguments_schema, id_, task, description, title, attrs=None
    ):
        """Create a new instance of a job."""
        if not attrs:
            attrs = {}
        return type(
            job_cls_name,
            (JobType,),
            dict(
                id=id_,
                arguments_schema=arguments_schema,
                task=task,
                description=description,
                title=title,
                **attrs,
            ),
        )

    @classmethod
    def build_task_arguments(cls, job_obj, since=None, **kwargs):
        """Override to define extra arguments to be injected on task execution.

        Args:
            job_obj (Job): the Job object.
            since (datetime): last time the job was executed, or None if never
                executed.

        Returns:
            dict: arguments to be injected on task execution.
        """
        return {}

    @classmethod
    def _build_task_arguments(cls, job_obj, since=None, custom_args=None, **kwargs):
        """Build dict of arguments injected on task execution.

        Args:
            job_obj (Job): the Job object.
            since (datetime): last time the job was executed.
            custom_args (dict): when provided, takes precedence over any other
                provided argument.

        Returns:
            dict: arguments to be injected on task execution.
        """
        if custom_args:
            return custom_args

        last_success = job_obj.last_runs.get("success")

        if since is None and last_success and last_success.started_at:

            """
            The most common case: `since` has not been manually specified by the user, so we
            set it to the start time of the last successful job.

            We can add the UTC time zone as we store all dates as UTC in the database.
            For comparison with other dates in job implementors, it's useful to have TZ info in the timestamp.
            """

            since = last_success.started_at.replace(tzinfo=timezone.utc)

        """
        Otherwise, since is already specified as a datetime with a timezone (see PredefinedArgsSchema) or we have never
        run the job before so there is no logical value.
        """
        return {**cls.build_task_arguments(job_obj, since=since, **kwargs)}
