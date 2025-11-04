# Framework program using database.

import sys
import sqlite3

class Framework:
    def __init__(self):
        self.MENUFILE = "menu.cfg"
        self.TABLENAMEFILE = "config.cfg"
        self.DBFILE = "accounts.db"
        self.tableName = None
        self.fields = []
        self.records = []
        self.targetId = None
        self.loadTableNameFromFile()
        self.connection = sqlite3.connect(self.DBFILE)
        self.cursor = self.connection.cursor()
        self.loadFields()

    def loadTableNameFromFile(self):
        with open(self.TABLENAMEFILE) as fpTable:
            for line in fpTable:
                if line.startswith("tableName"):
                    self.tableName = line.split("=")[1].strip()
                    break
        if not self.tableName:
            print("Error: 'tableName' not found in config file.")
            sys.exit(1)

    def loadFields(self):
        self.cursor.execute(f"PRAGMA table_info({self.tableName})")
        tableInfo =self.cursor.fetchall()
        if not tableInfo:
            print(f"Error: Table '{self.tableName}' not found in database.")
            sys.exit(1)
        self.fields = [column[1] for column in tableInfo]
        print("Fields loaded from database: ", self.fields) 

    def showMenu(self):
        while True:
            self.printMenu()
            try:
                choice = int(input())
                if 1 <= choice <= 5:
                    operations = [self.create, self.showAll, self.update, self.delete, self.exit]
                    operations[choice - 1]()
                else:
                    print("Invalid choice. Please enter a number between 1 and 5.\n")
            except ValueError:
                print("Please enter a valid number.\n")

    def printMenu(self):
        with open(self.MENUFILE, "r") as fpMenu:
            menuLines = fpMenu.readlines()
            for menuLine in menuLines:
                print(menuLine, end = "")

    def readRecord(self):
        values = []
        for field in self.fields:
            value = input(f"Enter {field}: ")
            values.append(value)
        return values

    def executeDatabaseOperation(self, sqlQuery, values, successMessage):
        try:
            self.cursor.execute(sqlQuery, values)
            self.connection.commit()
            if self.cursor.rowcount == 0:
                print("No record affected\n.")
            else:
                print(successMessage)
        except sqlite3.IntegrityError as e:
            print(f"Error: {e}")
        except Exception as e: 
            print(f"Database error: {e}")

    def create(self):
        values = self.readRecord()
        placeHolders = ", ".join(["?"] * len(self.fields))
        sqlQuery = f"INSERT INTO {self.tableName} ({", ".join(self.fields)}) VALUES ({placeHolders})"
        self.executeDatabaseOperation(sqlQuery, values, "Record inserted successfully.")

    def printRecord(self, record):
        for index, field, in enumerate(self.fields):
            print(f"{field}: {record[index]}")
        print()

    def showAll(self):
        self.cursor.execute(f"SELECT * FROM {self.tableName}")
        records = self.cursor.fetchall()
        if not records:
            print("No records found.\n")
            return
        for record in records:
            self.printRecord(record)

    def getMatchedRecord(self, operation):
        fieldName = self.fields[0]
        self.targetId = input(f"Enter target {fieldName} to {operation}: ")
        sqlQuery = f"SELECT * FROM {self.tableName} WHERE {fieldName} = ?"
        self.cursor.execute(sqlQuery, (self.targetId,))
        record = self.cursor.fetchone()
        if record:
            print(f"\nRecord found: {record}\n")
            return record
        else:
            print(f"No record found with {fieldName}: {self.targetId}")
            return None
        
    def update(self):
        record = self.getMatchedRecord("update")
        if not record:
            return
        updates = []
        newValues = []
        for field in self.fields[1:]:
            value = input(f"Enter new {field}: ")
            updates.append(f"{field} = ?")
            newValues.append(value.strip())
        newValues.append(self.targetId)
        sqlQuery = f"UPDATE {self.tableName} set {", ".join(updates)} WHERE {self.fields[0]} = ?"
        self.executeDatabaseOperation(sqlQuery, newValues, "Record updated successfully.")

    def delete(self):
        record = self.getMatchedRecord("delete")
        if not record:
            return
        confirm = input("Are you sure do you want to delete this record? (y/n): ")
        if confirm.lower() != "y":
            print("Deletion cancelled.")
            return 
        sqlQuery = f"DELETE FROM {self.tableName} WHERE {self.fields[0]} = ?"
        self.executeDatabaseOperation(sqlQuery, (self.targetId,), "Record deleted successfully.")

    def exit(self):
        self.connection.close()
        print("Program terminated successfully.\n")
        sys.exit(0)

def main():
    app = Framework()
    app.showMenu()

main()