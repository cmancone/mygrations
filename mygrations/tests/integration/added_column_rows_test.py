import unittest

from mygrations.core.commands.plan import Plan
from mygrations.tests.mocks.db.mysql.db_structure import DbStructure


class AddedColumnRowsTest(unittest.TestCase):
    original = """
        CREATE TABLE `roles` (
            `id` INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,
            `name` VARCHAR(255) NOT NULL DEFAULT '',
            PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8;
    """
    extended = """
        CREATE TABLE `roles` (
            `id` INT(10) UNSIGNED NOT NULL AUTO_INCREMENT,
            `name` VARCHAR(255) NOT NULL DEFAULT '',
            `description` VARCHAR(255) NOT NULL DEFAULT '',
            PRIMARY KEY (`id`)
        ) ENGINE=InnoDB DEFAULT CHARSET=utf8;
    """
    insert = "INSERT INTO roles (id, name, description) VALUES (1, 'admin', 'Administrator');"

    def plan(self, schema, row, insert):
        connection = DbStructure({"roles": schema}, {"roles": [row]})
        plan = Plan({"connection": connection, "sql_files": [self.extended + insert]})
        return [str(command) for command in plan.build_commands()]

    def test_update_after_adding_column(self):
        commands = self.plan(self.original, {"id": 1, "name": "admin"}, self.insert)
        self.assertEqual(
            [
                "SET FOREIGN_KEY_CHECKS=0;",
                "ALTER TABLE `roles` ADD `description` VARCHAR(255) NOT NULL DEFAULT '' AFTER `name`;",
                "UPDATE `roles` SET `name`='admin', `description`='Administrator' WHERE id='1';",
                "SET FOREIGN_KEY_CHECKS=1;",
            ],
            commands,
        )

    def test_no_update_after_migration(self):
        row = {"id": 1, "name": "admin", "description": "Administrator"}
        self.assertEqual([], self.plan(self.extended, row, self.insert))

    def test_ignore_columns_omitted_from_insert(self):
        row = {"id": 1, "name": "admin", "description": "Custom description"}
        self.assertEqual([], self.plan(self.extended, row, "INSERT INTO roles (id, name) VALUES (1, 'admin');"))
