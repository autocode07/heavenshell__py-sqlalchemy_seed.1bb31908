# -*- coding: utf-8 -*-
"""
    sqlalchemy_seed.seed_mixin
    ~~~~~~~~~~~~~~~~~~~~~~~~~~

    Mixin class for unittest.


    :copyright: (c) 2017 Shinya Ohyanagi, All rights reserved.
    :license: BSD, see LICENSE for more details.
"""
from . import (
    create_table,
    drop_table,
    load_fixture_files,
    load_fixtures,
)


class SeedMixin(object):
    base = None
    session = None
    fixtures = []
    fixtures_setup_class = False
    fixtures_paths = None

    def _create_fixtures(self):
        """TODO: Implement this function"""
        if not self.fixtures:
            return
        
        for fixture in self.fixtures:
            if hasattr(fixture, '__call__'):
                # If fixture is a callable, call it
                fixture_data = fixture()
            else:
                # If fixture is data, use it directly
                fixture_data = fixture
            
            if isinstance(fixture_data, (list, tuple)):
                for item in fixture_data:
                    self.session.add(item)
            else:
                self.session.add(fixture_data)
        
        self.session.commit()

    def _drop_fixtures(self):
        """TODO: Implement this function"""
        if self.base is None:
            return
        
        # Drop all tables and recreate them
        self.base.metadata.drop_all(bind=self.session.bind)
        self.base.metadata.create_all(bind=self.session.bind)

    @classmethod
    def setUpClass(cls):
        """TODO: Implement this function"""
        if cls.fixtures_setup_class:
            instance = cls()
            instance._create_fixtures()

    @classmethod
    def tearDownClass(cls):
        """TODO: Implement this function"""
        if cls.fixtures_setup_class:
            instance = cls()
            instance._drop_fixtures()

    def setUp(self):
        """TODO: Implement this function"""
        if not self.fixtures_setup_class:
            self._create_fixtures()

    def tearDown(self):
        """TODO: Implement this function"""
        if not self.fixtures_setup_class:
            self._drop_fixtures()
