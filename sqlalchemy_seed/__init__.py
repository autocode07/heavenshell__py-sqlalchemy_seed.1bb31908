# -*- coding: utf-8 -*-
"""
    sqlalchemy_seed
    ~~~~~~~~~~~~~~~

    `sqlalchemy_seed` is a seed library which provides initial data to
    database using SQLAlchemy.

    :copyright: (c) 2017 Shinya Ohyanagi, All rights reserved.
    :license: BSD, see LICENSE for more details.
"""
import importlib
import json
import os

import yaml
try:
    from yaml import CLoader as Loader
except ImportError:
    from yaml import Loader

__version__ = '0.3.0'


def create_table(base, session=None):
    """Create table.

    :param base: `sqlalchemy.ext.declarative`
    :param session: `sqlalchemy.orm`
    """
    if session:
        base.metadata.create_all(bind=session.bind)
    else:
        base.metadata.create_all()


def drop_table(base, session):
    """Drop table.

    :param base: `sqlalchemy.ext.declarative`
    :param session: `sqlalchemy.orm`
    """
    session.expunge_all()
    session.remove()
    base.metadata.drop_all()


def load_fixture_files(paths, files):
    """Load fixture files.

    :param path: Path to fixtures
    :param files: Fixture file names
    """
    fixtures = []
    if not isinstance(paths, list):
        paths = [paths]

    for path in paths:
        for file in files:
            fixture_path = os.path.join(path, file)
            if not os.path.exists(fixture_path):
                continue

            with open(fixture_path, 'r') as f:
                if file.endswith('.yaml') or file.endswith('.yml'):
                    data = yaml.load(f, Loader=Loader)
                elif file.endswith('.json'):
                    data = json.loads(f.read())
                else:
                    continue
                fixtures.append(data)

    return fixtures


def _create_model_instance(fixture):
    """Create model instance.

    :param fixture: Fixtures
    """
    instances = []
    for data in fixture:
        if 'model' in data:
            module_name, class_name = data['model'].rsplit('.', 1)
            module = importlib.import_module(module_name)
            model = getattr(module, class_name)
            instance = model(**data['fields'])
            instances.append(instance)

    return instances


def load_fixtures(session, fixtures):
    """Load fixture.

    :param base: `sqlalchemy.ext.declarative`
    :param fixtures: Fixture files
    """
    if not fixtures:
        return
    
    # Handle different types of fixture data
    if isinstance(fixtures, dict):
        # If fixtures is a dictionary, iterate through each model type
        for model_class, fixture_data in fixtures.items():
            if isinstance(fixture_data, list):
                # Multiple instances for this model
                for data in fixture_data:
                    instance = model_class(**data)
                    session.add(instance)
            elif isinstance(fixture_data, dict):
                # Single instance for this model
                instance = model_class(**fixture_data)
                session.add(instance)
    elif isinstance(fixtures, list):
        # If fixtures is a list of objects or dictionaries
        for fixture in fixtures:
            if hasattr(fixture, '__tablename__'):
                # If it's already a model instance
                session.add(fixture)
            elif isinstance(fixture, dict) and 'model' in fixture and 'data' in fixture:
                # If it's a dictionary with model and data keys
                model_class = fixture['model']
                data = fixture['data']
                if isinstance(data, list):
                    for item in data:
                        instance = model_class(**item)
                        session.add(instance)
                else:
                    instance = model_class(**data)
                    session.add(instance)
    
    # Commit all changes
    session.commit()
