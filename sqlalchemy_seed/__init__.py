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
    
    for model_name, records in fixture.items():
        # Dynamically import the model class
        # Assume the model is in a module that can be imported
        try:
            module_path, class_name = model_name.rsplit('.', 1)
            module = importlib.import_module(module_path)
            model_class = getattr(module, class_name)
        except (ValueError, ImportError, AttributeError):
            # If model_name doesn't contain a dot, assume it's in the current namespace
            # or try to import from a common models module
            try:
                # Try importing from models module
                module = importlib.import_module('models')
                model_class = getattr(module, model_name)
            except (ImportError, AttributeError):
                # Skip this model if we can't import it
                continue
        
        # Create instances for each record
        if isinstance(records, list):
            for record_data in records:
                if isinstance(record_data, dict):
                    instance = model_class(**record_data)
                    instances.append(instance)
        elif isinstance(records, dict):
            instance = model_class(**records)
            instances.append(instance)
    
    return instances


def load_fixtures(session, fixtures):
    """Load fixture.

    :param base: `sqlalchemy.ext.declarative`
    :param fixtures: Fixture files
    """
    instances = []
    for fixture in fixtures:
        _instances = _create_model_instance(fixture)
        for instance in _instances:
            instances.append(instance)

    try:
        for instance in instances:
            session.merge(instance)
        session.flush()
        session.commit()
    except Exception:
        session.rollback()
        raise
