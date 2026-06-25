
# Basic libraries to import for completing the whole work.
from Scrapping import *
import sys
from PyQt5.QtCore import Qt
from PyQt5.uic import loadUi
from PyQt5.QtWidgets import *
from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QWidget, QPushButton
import csv
import pandas as pd
from functions import *
from PyQt5.QtWidgets import QApplication, QMainWindow, QLabel, QMessageBox
from PyQt5.QtWidgets import QApplication, QMainWindow, QVBoxLayout, QPushButton, QListWidget, QListWidgetItem, QLabel, QMessageBox, QWidget
import time
from PyQt5.QtCore import QThread, pyqtSignal

class Worker(QThread):
    # Signal to notify the main thread that the work is done
    finished = pyqtSignal(str)
    progress=pyqtSignal(list)
    def __init__(self, scrap_function):
        super().__init__()
        self.scrap_function = scrap_function  # Pass the scraping function
        self.IsPaused=False
        self.IsRunning=False
    def run(self):
        # Call the scraping function in the background
        self.scrap_function()  # Perform the scraping

        # After the task is done, emit a signal to update the UI
        self.finished.emit("Task Completed!")
        
    def pause(self):
        self.IsPaused = True
    def stop(self):
        # Stops the thread
        self.IsRunning = False
    def resume(self):
        self.IsPaused=False
class Mainwindow(QMainWindow):
    def __init__(self):
        super(Mainwindow,self).__init__()
        self.SelectedNumbers=[]
        loadUi("untitled.ui",self) # Here we imported the QT Designer file which we made as Python GUI FIle.
        self.setWindowFlags(Qt.Window | Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        self.SelectedNumbers = []
        self.setWindowTitle('My Application')
        self.DataList=[]
        self.LoadTable()
        self.SortButton.clicked.connect(self.StartSorting)
        self.LoadButton.clicked.connect(self.LoadData)
        self.SelectButton.clicked.connect(self.open_number_selection)
        self.SearchButton.clicked.connect(self.perform_search)
        self.AgainLoadButton.clicked.connect(self.LoadTableForCSV)
        self.progressBar.setValue(0)
        self.FirstLabel.adjustSize()
        self.SearchBar1.setPlaceholderText('Search Column 1')
        self.SearchBar2.setPlaceholderText('Search Column 2')
        self.SearchBar3.setPlaceholderText('Search Column 3')
        self.SearchBar4.setPlaceholderText('Search Column 4')
        self.SearchBar5.setPlaceholderText('Search Column 5')
        self.SearchBar6.setPlaceholderText('Search Column 6')
        self.SearchBar7.setPlaceholderText('Search Column 7')
        self.RestartButton.clicked.connect(self.StartScrapping)
        self.PauseButton.clicked.connect(self.pause_scrapping)
        self.StopButton.clicked.connect(self.stop_scrapping)
        self.ResumeButton.clicked.connect(self.Resume_scrapping)

        self.SearchField=[]
        self.SearchField.append(self.SearchBar1)
        self.SearchField.append(self.SearchBar2)
        self.SearchField.append(self.SearchBar3)
        self.SearchField.append(self.SearchBar4)
        self.SearchField.append(self.SearchBar5)
        self.SearchField.append(self.SearchBar6)
        self.SearchField.append(self.SearchBar7)
        text=self.LoadDataComboBox.currentText()
        self.worker = None

    
    def is_column_string(table_data, column_indices):
        flag=False
        for column_idx in column_indices:
            for value in [row[column_idx] for row in table_data]:
                try:
                    float(value)  or int(value)# Try to convert to float
                except ValueError:
                    flag=True
                    return True
                    break  # No need to check further in this column
        return flag        
        
    def pause_scrapping(self):
        if self.worker:
            self.worker.pause()
    def Resume_scrapping(self):
        if self.worker:
            self.worker.resume()
    def stop_scrapping(self):
        if self.worker:
            self.worker.stop()
    def increase_progress(self, value):
        # Get the current value of the progress bar
        current_value = self.progressBar.value()
        length=len(value)
        percentage=(length/100)*100
        # Set the new value (increase by 10 until it reaches 100)
        if current_value < 100:
            self.progressBar.setValue(percentage)
            
    def perform_search(self):
        variable = self.comboBox.currentText().strip()
        condition = self.comboBox_2.currentText().strip()  
        search_values = [field.text().strip().lower() for field in self.SearchField]

        for row in range(self.DataTable.rowCount()):
            show_row = True  # Start with the assumption to show the row

            # For each row, evaluate the visibility based on search conditions
            for col in range(self.DataTable.columnCount()):
                item = self.DataTable.item(row, col)
                search_value = search_values[col]

                if item is not None:
                    item_text = item.text().lower()
                    condition_met = False  # Reset for each cell

                    # Check for each search condition
                    if variable == 'Contains':
                        condition_met = search_value in item_text if search_value else False
                    elif variable == 'Starts with':
                        condition_met = item_text.startswith(search_value) if search_value else False
                    elif variable == 'Ends with':
                        condition_met = item_text.endswith(search_value) if search_value else False

                    # Apply the conditions
                    if condition == 'AND':
                        if search_value and not condition_met:
                            show_row = False  # If one does not meet, hide the row
                            break  # No need to check further

                    elif condition == 'OR':
                        if search_value and condition_met:
                            show_row = True  # At least one condition met
                            break  # No need to check further

                    elif condition == 'NOT':
                        if search_value and condition_met:
                            show_row = False  # If one condition met, hide the row
                            break  # No need to check further

            # Set the row visibility based on the evaluated conditions
            self.DataTable.setRowHidden(row, not show_row)

        
    def LoadData(self):
        text=self.LoadDataComboBox.currentText()
        if text=="From CSV":            
            DataList=self.LoadTableForCSV()
    def StartScrapping(self):
        self.worker = Worker(self.Scrapping)
        self.worker.IsRunning=True
        if self.worker.IsRunning==True:
            self.worker.start()

    def is_column_string(column_data):
        for value in column_data:
            try:
                float(value) or int(value)  # Try to convert to float
            except ValueError:
                return True  # If conversion fails, it's likely a string
        return False
            
    def ClearAllData(self):
        # Clear all data from the table while keeping the headers
        self.DataTable.setRowCount(0)  # This will clear all rows
        
    def ShowSelectedOption(self):
        # Get the selected option from the combo box
        selected_option = self.SortingComboBox.currentText()
        return selected_option 
    
    def LoadTable(self):
        self.DataTable.setColumnCount(7)
        self.DataTable.setHorizontalHeaderLabels(['Mobile Name','Price','Discount','Rating','Company Name','Description','Color'])    
    def LoadTableForCSV(self):
        self.DataTable.setRowCount(0)
        df=ReadArrayFromCsv('data.csv')
        colums=df.columns
        self.DataTable.setColumnCount(7)
        self.DataTable.setHorizontalHeaderLabels(['Mobile Name','Price','Discount','Rating','Company Name','Description','Color'])
        rows=df.to_numpy()
        list=[]
        for row in rows:
            list.append(row)
        lists=[]
        for number in list:
            lists.append(number)
        self.DataTable.setRowCount(len(list))
        roww=0
        for row in list:
            row[0]=str(row[0])
            row[1]=str(row[1])
            row[2]=str(row[2])
            row[3]=str(row[3])
            row[4]=str(row[4])
            row[5]=str(row[5])
            row[6]=str(row[6])
            self.DataTable.setItem(roww, 0 , QtWidgets.QTableWidgetItem((row[0])))
            self.DataTable.setItem(roww, 1 , QtWidgets.QTableWidgetItem((row[1])))
            self.DataTable.setItem(roww, 2 , QtWidgets.QTableWidgetItem((row[2])))
            self.DataTable.setItem(roww, 3 , QtWidgets.QTableWidgetItem((row[3])))
            self.DataTable.setItem(roww, 4 , QtWidgets.QTableWidgetItem((row[4])))
            self.DataTable.setItem(roww, 5 , QtWidgets.QTableWidgetItem((row[5])))
            self.DataTable.setItem(roww, 6 , QtWidgets.QTableWidgetItem((row[6])))
            roww +=1
        return lists 
    
        
    def TextFromCombobox(self):
        selected_option = self.SortingComboBox.currentText()
        return selected_option
 
    def convert_data_to_original_type(self, table_data):
        column_types = []
        for col_idx in range(len(table_data[0])):
            is_string = False
            is_float = False
            is_int = False
            for row in table_data:
                value = row[col_idx]
                try:
                    float_value = float(value)
                    if float_value.is_integer():
                        is_int = True
                    else:
                        is_float = True
                except ValueError:
                    is_string = True
                    break
            if is_string:
                column_types.append(str)
            elif is_float:
                column_types.append(float)
            else:
                column_types.append(int)

        converted_data = []
        for row in table_data:
            converted_row = []
            for col_idx, value in enumerate(row):
                converted_row.append(column_types[col_idx](value))
            converted_data.append(converted_row)

        return converted_data   
    def GetAllData(self):
        # Get the number of rows and columns
        row_count = self.DataTable.rowCount()
        column_count = self.DataTable.columnCount()

        # Retrieve all data from the table
        all_data = []
        for row in range(row_count):
            row_data = []
            for column in range(column_count):
                item = self.DataTable.item(row, column)
                if item is not None:
                    row_data.append(item.text())
                else:
                    row_data.append('')  # Handle empty cells
            all_data.append(row_data)
        return all_data
    def StartSorting(self):
        print(self.SelectedNumbers)
        if len(self.SelectedNumbers)>0:
            print("hamdan")
            Text=self.TextFromCombobox()
            Sort=Text
            list=self.GetAllData()
            list=self.convert_data_to_original_type(list)
            TimeTaken=0
            if len(list)>0:
                SortedList=[]
                if Text=="Bubble Sort":
                    print("bubble Sort")
                    start=time.time()
                    SortedList=BubbleSort(list, self.SelectedNumbers)
                    print(SortedList)
                    print("owais")
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Selection Sort":
                    start=time.time()
                    SortedList=SelectionSort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Insertion Sort":
                    start=time.time()
                    SortedList=InsertionSort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Merge Sort":
                    start=time.time()
                    SortedList=MergeSort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Quick Sort":
                    start=time.time()
                    SortedList=QuickSort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Counting Sort":
                    if  self.check_column_types(list, self.SelectedNumbers)==False:
                        start=time.time()
                        SortedList=CountingSort(list, self.SelectedNumbers)
                        End=time.time()
                        TimeTaken=End-start
                    else:
                        self.ShowMessageBox("Datatype cannot be stored using this sort", "information")
                elif Text=="Radix Sort":
                    if  self.check_column_types(list, self.SelectedNumbers):
                        start=time.time()
                        SortedList=RadixSort(list, self.SelectedNumbers)
                        End=time.time()
                        TimeTaken=End-start
                    else:
                        self.ShowMessageBox("Datatype cannot be stored using this sort", "ind=formation")
                elif Text=="Bucket Sort":
                    start=time.time()
                    SortedList=BucketSort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                elif Text=="Shell Sort":
                    start=time.time()
                    SortedList=Sort(list, self.SelectedNumbers)
                    End=time.time()
                    TimeTaken=End-start
                if SortedList:
                    self.SelectedNumbers=None
                    self.ClearAllData()
                    self.UpdateTable(SortedList)
                    Message=f"The taken for {Sort} is {TimeTaken} s"
                    self.ShowMessageBox(Message, "Information")
            else:
                self.SelectedNumbers=None
                self.ShowMessageBox("No Data to Sort", "Message")
        else:
            self.ShowMessageBox("No Columns Selected.", "Infromation")
     
    def check_column_types(self, data_list, column_numbers):
        for data in data_list:
            if not isinstance(data, list):
                continue  # Skip non-list data
            for column_number in column_numbers:
                if column_number >= len(data):
                    continue  # Skip out-of-range column numbers
                value = data[column_number]
                try:
                    float(value)
                except ValueError:
                    return True
        return False
    def Search(self):
        List=self.GetAllData()
        list1=[]
        list1.append(self.SearchBar1.text())
        list1.append(self.SearchBar2.text())
        list1.append(self.SearchBar3.text())
        list1.append(self.SearchBar4.text())
        list1.append(self.SearchBar5.text())
        list1.append(self.SearchBar6.text())
        list1.append(self.SearchBar7.text())
    def ShowMessageBox(self, Message, Title):
       # Create a message box
       msg_box = QMessageBox()
       # Set the title and text of the message box
       msg_box.setWindowTitle(Title)
       msg_box.setText(Message)
       msg_box.setIcon(QMessageBox.Information)  # Set the icon (Information, Warning, Critical, etc.)
       
       # Add buttons (Yes, No, Cancel, etc.)
       msg_box.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)
       # Show the message box and capture the user's response
       response = msg_box.exec_()
       # Handle the user's response
       if response == QMessageBox.Ok:
           print("User clicked OK")
       else:
           print("User clicked Cancel")       
    
    
    def UpdateTable(self, List):
        self.DataTable.setRowCount(0)
        self.DataTable.setRowCount(len(List))
        roww=0
        for row in List:
            row[0]=str(row[0])
            row[1]=str(row[1])
            row[2]=str(row[2])
            row[3]=str(row[3])
            row[4]=str(row[4])
            row[5]=str(row[5])
            row[6]=str(row[6])
            self.DataTable.setItem(roww, 0 , QtWidgets.QTableWidgetItem((row[0])))
            self.DataTable.setItem(roww, 1 , QtWidgets.QTableWidgetItem((row[1])))
            self.DataTable.setItem(roww, 2 , QtWidgets.QTableWidgetItem((row[2])))
            self.DataTable.setItem(roww, 3 , QtWidgets.QTableWidgetItem((row[3])))
            self.DataTable.setItem(roww, 4 , QtWidgets.QTableWidgetItem((row[4])))
            self.DataTable.setItem(roww, 5 , QtWidgets.QTableWidgetItem((row[5])))
            self.DataTable.setItem(roww, 6 , QtWidgets.QTableWidgetItem((row[6])))
            roww +=1    
        
    def open_number_selection(self):
    # List widget for selecting numbers 0 to 6
        list_widget = QListWidget()
        list_widget.setSelectionMode(QListWidget.MultiSelection)

        # Add numbers 0 to 6 to the list
        for i in range(0, 7):
            item = QListWidgetItem(str(i))
            list_widget.addItem(item)

        # Add the list widget to a message box
        msg_box = QMessageBox()
        msg_box.setWindowTitle("Select Numbers")
        msg_box.setText("Please select the numbers you want.")
        layout = msg_box.layout()
        layout.addWidget(list_widget)
        msg_box.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)

        # Show the message box and wait for response
        response = msg_box.exec_()

        if response == QMessageBox.Ok:
            # Get the selected items
            selected_items = list_widget.selectedItems()
            # Extract the text from each selected item and convert to integers
            self.SelectedNumbers = [int(item.text()) for item in selected_items]

            # Convert the list of integers to a comma-separated string manually
            selected_numbers_str = ', '.join([str(num) for num in self.SelectedNumbers])
    def Scrapping(self):
    # Fix the path to Chrome WebDriver
        service = Service(executable_path=r'D:\\UET\\3rd semester\\DSA\\chromedriver-win64\\chromedriver.exe')
        driver = webdriver.Chrome(service=service)

        # Output CSV file path
        output_csv = 'Output.csv'
        BrandName = "Fender"

        # Lists to store data across all pages
        Names = []  
        Secondary_Info = []   
        Price = []
        Solds = []
        Watchers = []
        Discount = []
        Seller_Names = []
        Items_Sold = []
        Reliabilities = []

        # Loop over pages
        for i in range(1, 43):  # Adjust these values based on the actual page range
            
                
            print(f"Processing page {i}")
            page = f'https://www.ebay.com/sch/i.html?_from=R40&_nkw=guitars&_sacat=0&_oaa=1&rt=nc&Brand={BrandName}&_dcat=33034&_ipg=240&_pgn={i}'
            driver.get(page)

            try:
                # Wait for the page to load the product titles
                WebDriverWait(driver, 30).until(EC.presence_of_element_located((By.CLASS_NAME, 's-item__title')))
            except Exception as e:
                print(f"Error loading page {i}: {e}")
                continue  # Skip this page if it doesn't load properly

            # Scroll to the bottom to ensure all items are loaded
            driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(10)  # Wait to ensure the page is fully loaded

            # Extract page source and parse it using BeautifulSoup
            content = driver.page_source
            soup = BeautifulSoup(content, 'html.parser')

            # Find all product elements
            elements = soup.findAll('div', attrs={'class': 's-item__info clearfix'})

            # Track products processed in this page
            products_processed = 0
            products_skipped = 0

            # Loop through each product entry and extract details
            for a in elements:
                # Extract product name and other info
                names = a.find('div', attrs={'class': 's-item__title'})
                secondary_info = a.find('span', attrs={'class': 'SECONDARY_INFO'})
                price = a.find('span', attrs={'class': 's-item__price'})
                List = a.findAll('span', attrs={'class': 'BOLD'})  # This might not be available for all items

                # Extract additional information if available
                discounts = a.find('span', attrs={'class': 's-item__discount'})
                seller_info = a.find('span', attrs={'class': 's-item__seller-info'})

                # Check if the product name and price exist
                if names and price:
                    solds = extract_solds(" ".join([b.get_text() for b in List]))
                    watchers = extract_watchers(" ".join([b.get_text() for b in List]))

                    seller_name = "N/A"
                    items_sold = "N/A"
                    reliability = "N/A"

                    # Check if seller_info is not None before processing
                    if seller_info:
                        text_c = seller_info.get_text()  # Get the text from the seller_info
                        seller_name = extract_seller_name(text_c)
                        items_sold = extract_items_sold(text_c)
                        reliability = extract_reliability(text_c)

                    # Append data to lists
                    Names.append(names.text.strip())
                    Secondary_Info.append(secondary_info.text.strip() if secondary_info else 'N/A')
                    Price.append(price.text.strip())
                    Solds.append(solds)
                    Watchers.append(watchers)
                    Discount.append(discounts.text.strip() if discounts else 'N/A')
                    Seller_Names.append(seller_name)
                    Items_Sold.append(items_sold)
                    Reliabilities.append(reliability)

                    products_processed += 1
                    self.worker.progress.emit(Names)
                    self.increase_progress(Names)
                else:
                    products_skipped += 1

            print(f"Page {i}: Processed {products_processed}, Skipped {products_skipped}")
            while self.worker.IsPaused:
                time.sleep(0.1)  # Wait
            if self.worker.IsRunning==False:
                df = pd.DataFrame({
                'Names': Names, 
                'Secondary_Info': Secondary_Info, 
                'Prices': Price, 
                'Solds': Solds, 
                'Watches': Watchers, 
                'Discount': Discount, 
                'Seller_Names': Seller_Names,
                'Items_Sold': Items_Sold,
                'Reliabilities': Reliabilities
                })
        
                df.to_csv(output_csv, mode='w', header=True, index=False, encoding='utf-8')

                driver.quit()
            

        # After all pages are scraped, write the data to CSV
        df = pd.DataFrame({
            'Names': Names, 
            'Secondary_Info': Secondary_Info, 
            'Prices': Price, 
            'Solds': Solds, 
            'Watches': Watchers, 
            'Discount': Discount, 
            'Seller_Names': Seller_Names,
            'Items_Sold': Items_Sold,
            'Reliabilities': Reliabilities
        })
        
        df.to_csv(output_csv, mode='w', header=True, index=False, encoding='utf-8')

        # Close the driver
        driver.quit()

        print(f"Scraping complete. Data saved to {output_csv}")
# main

app = QApplication(sys.argv)
window = Mainwindow()
window.show()
sys.exit(app.exec_())



