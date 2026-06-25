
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
from SortingFunctions import *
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
        loadUi("untitled1.ui",self) # Here we imported the QT Designer file which we made as Python GUI FIle.
        self.setWindowFlags(Qt.Window | Qt.WindowMinimizeButtonHint | Qt.WindowCloseButtonHint)
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        self.SelectedNumbers = []
        self.setWindowTitle('My Application')
        self.DataList=[]
        self.LoadTable()
        self.SortButton.clicked.connect(self.StartSorting)
        self.ClearRecords.clicked.connect(self.ClearAllData)
        self.SelectButton.clicked.connect(self.SelectColumns)
        self.SearchButton.clicked.connect(self.performsearch)
        self.AgainLoadButton.clicked.connect(self.LoadTableForCSV)
        self.progressBar.setValue(0)
        self.SearchBar1_3.setPlaceholderText('Search Column 1')
        self.SearchBar2_3.setPlaceholderText('Search Column 2')
        self.SearchBar3_3.setPlaceholderText('Search Column 3')
        self.SearchBar4_3.setPlaceholderText('Search Column 4')
        self.SearchBar5_3.setPlaceholderText('Search Column 5')
        self.SearchBar6_3.setPlaceholderText('Search Column 6')
        self.SearchBar7_3.setPlaceholderText('Search Column 7')
        self.lineEdit.setPlaceholderText('Search Column 8')
        self.lineEdit2.setPlaceholderText('Search Column 9')
        self.RestartButton_2.clicked.connect(self.StartScrapping)
        self.PauseButton_2.clicked.connect(self.pause_scrapping)
        self.StopButton_3.clicked.connect(self.stop_scrapping)
        self.ResumeButton_3.clicked.connect(self.Resume_scrapping)

        self.SearchField=[]
        self.SearchField.append(self.SearchBar1_3)
        self.SearchField.append(self.SearchBar2_3)
        self.SearchField.append(self.SearchBar3_3)
        self.SearchField.append(self.SearchBar4_3)
        self.SearchField.append(self.SearchBar5_3)
        self.SearchField.append(self.SearchBar6_3)
        self.SearchField.append(self.SearchBar7_3)
        self.SearchField.append(self.lineEdit)
        self.SearchField.append(self.lineEdit2)
        self.worker = None
        for label in self.findChildren(QLabel):
            label.adjustSize()

    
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
        percentage=(length/25000)*100
        # Set the new value (increase by 10 until it reaches 100)
        if current_value < 100:
            self.progressBar.setValue(percentage)
            
    def performsearch(self):
        variable = self.comboBox.currentText().strip()

        condition_type = self.comboBox_2.currentText().strip()  
        search_values = [field.text().strip().lower() for field in self.SearchField]
        
        for row in range(self.Table.rowCount()):
            if condition_type == 'AND':
                show_row = True 
            elif condition_type == 'OR':
                show_row = False 
            elif condition_type == 'NOT':
                show_row = True  
                
            for col in range(self.Table.columnCount()):
                item = self.Table.item(row, col)
                search_value = search_values[col]

                if item is not None:
                    item_text = item.text().lower()

                    if variable == 'Contains':
                        condition_met = search_value and search_value in item_text
                    elif variable == 'Starts with':
                        condition_met = search_value and item_text.startswith(search_value)
                    elif variable == 'Ends with':
                        condition_met = search_value and item_text.endswith(search_value)

                    if condition_type == 'AND':
                        if search_value and not condition_met:
                            show_row = False
                            break 
                    elif condition_type == 'OR':
                        if search_value and condition_met:
                            show_row = True
                            break 
                    elif condition_type == 'NOT':
                       
                        if search_value and condition_met:
                            show_row = False
                            break 
                else:
                    if search_value:
                        if condition_type == 'AND':
                            show_row = False
                            break
                        elif condition_type == 'NOT':
                            continue  
            self.Table.setRowHidden(row, not show_row)

        
    def LoadData(self):
        text=self.LoadDataComboBox.currentText()          
        DataList=self.LoadTableForCSV()
    def StartScrapping(self):
        
        self.worker = Worker(self.Scrapping)
        self.worker.IsRunning=True
        if self.worker.IsRunning==True:
            self.worker.start()
            
    def ClearAllData(self):
        # Clear all data from the table while keeping the headers
        self.Table.setRowCount(0)  # This will clear all rows
        
    def ShowSelectedOption(self):
        # Get the selected option from the combo box
        selected_option = self.SortingComboBox.currentText()
        return selected_option 
    
    def LoadTable(self):
        self.Table.setColumnCount(9)
        self.Table.setHorizontalHeaderLabels(['Name','Secondary_ Information','Price','Solds','Watchers','Discounts','Seller Name', 'Items Sold', 'Reliability'])    
    def LoadTableForCSV(self):
        self.Table.setRowCount(0)
        df=ReadArrayFromCsv('data.csv')
        rows=df.to_numpy()
        list=[]
        for row in rows:
            list.append(row)
        lists=[]
        for number in list:
            lists.append(number)
        self.Table.setRowCount(len(list))
        roww=0
        for row in list:
            row[0]=str(row[0])
            row[1]=str(row[1])
            row[2]=str(row[2])
            row[3]=str(row[3])
            row[4]=str(row[4])
            row[5]=str(row[5])
            row[6]=str(row[6])
            row[7]=str(row[7])
            row[8]=str(row[8])
            self.Table.setItem(roww, 0 , QtWidgets.QTableWidgetItem((row[0])))
            self.Table.setItem(roww, 1 , QtWidgets.QTableWidgetItem((row[1])))
            self.Table.setItem(roww, 2 , QtWidgets.QTableWidgetItem((row[2])))
            self.Table.setItem(roww, 3 , QtWidgets.QTableWidgetItem((row[3])))
            self.Table.setItem(roww, 4 , QtWidgets.QTableWidgetItem((row[4])))
            self.Table.setItem(roww, 5 , QtWidgets.QTableWidgetItem((row[5])))
            self.Table.setItem(roww, 6 , QtWidgets.QTableWidgetItem((row[6])))
            self.Table.setItem(roww, 7 , QtWidgets.QTableWidgetItem((row[7])))
            self.Table.setItem(roww, 8 , QtWidgets.QTableWidgetItem((row[8])))
            roww +=1
        return lists 
    
        
    def TextFromCombobox(self):
        selected_option = self.SortingComboBox_2.currentText()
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
        row_count = self.Table.rowCount()
        column_count = self.Table.columnCount()

        # Retrieve all data from the table
        all_data = []
        for row in range(row_count):
            row_data = []
            for column in range(column_count):
                item = self.Table.item(row, column)
                if item is not None:
                    row_data.append(item.text())
                else:
                    row_data.append('')  # Handle empty cells
            all_data.append(row_data)
        return all_data
    def check_presence(self, ListA, ListB):
        """
        Returns True if any number in ListA is present in ListB, False otherwise.

        Args:
            ListA (list): The list of numbers to check
            ListB (list): The list of numbers to search in

        Returns:
            bool: True if any number in ListA is present in ListB, False otherwise
        """
        setB = set(ListB)
        return any(num in setB for num in ListA)
    def StartSorting(self):
        if len(self.SelectedNumbers)>0:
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
                    if  self.check_presence( self.SelectedNumbers, [0, 1,2, 5,6,8 ])==False:
                        start=time.time()
                        SortedList=CountingSort(list, self.SelectedNumbers)
                        End=time.time()
                        TimeTaken=End-start
                    else:
                        self.ShowMessageBox("This sorting alogorithm is not valid for this type of data", "information")
                elif Text=="Radix Sort":
                    if  self.check_presence( self.SelectedNumbers, [0, 1,2, 5,6,8 ])==False:
                        start=time.time()
                        SortedList=RadixSort(list, self.SelectedNumbers)
                        End=time.time()
                        TimeTaken=End-start
                    else:
                        self.ShowMessageBox("This sorting alogorithm is not valid for this type of data", "information")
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
        self.Table.setRowCount(0)
        self.Table.setRowCount(len(List))
        roww=0
        for row in List:
            row[0]=str(row[0])
            row[1]=str(row[1])
            row[2]=str(row[2])
            row[3]=str(row[3])
            row[4]=str(row[4])
            row[5]=str(row[5])
            row[6]=str(row[6])
            row[7]=str(row[7])
            row[8]=str(row[8])
            self.Table.setItem(roww, 0 , QtWidgets.QTableWidgetItem((row[0])))
            self.Table.setItem(roww, 1 , QtWidgets.QTableWidgetItem((row[1])))
            self.Table.setItem(roww, 2 , QtWidgets.QTableWidgetItem((row[2])))
            self.Table.setItem(roww, 3 , QtWidgets.QTableWidgetItem((row[3])))
            self.Table.setItem(roww, 4 , QtWidgets.QTableWidgetItem((row[4])))
            self.Table.setItem(roww, 5 , QtWidgets.QTableWidgetItem((row[5])))
            self.Table.setItem(roww, 6 , QtWidgets.QTableWidgetItem((row[6])))
            self.Table.setItem(roww, 7 , QtWidgets.QTableWidgetItem((row[7])))
            self.Table.setItem(roww, 8 , QtWidgets.QTableWidgetItem((row[8])))
            roww +=1    
        
    def SelectColumns(self):
    # List widget for selecting numbers 0 to 6
        list_widget = QListWidget()
        list_widget.setSelectionMode(QListWidget.MultiSelection)

        for i in range(0, 9):
            item = QListWidgetItem(str(i))
            list_widget.addItem(item)

        msg_box = QMessageBox()
        msg_box.setWindowTitle("Select Numbers")
        msg_box.setText("Please select the numbers you want.")
        layout = msg_box.layout()
        layout.addWidget(list_widget)
        msg_box.setStandardButtons(QMessageBox.Ok | QMessageBox.Cancel)

        response = msg_box.exec_()

        if response == QMessageBox.Ok:
            selected_items = list_widget.selectedItems()
            self.SelectedNumbers = [int(item.text()) for item in selected_items]
            selected_numbers_str = ', '.join([str(num) for num in self.SelectedNumbers])
    def LoadTableForScrapping(self):
        self.DataTable.setRowCount(0)
        df=ReadArrayFromCsv('Output.csv')
        colums=df.columns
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
            row[7]=str(row[7])  
            row[8]=str(row[8])            
            self.DataTable.setItem(roww, 0 , QtWidgets.QTableWidgetItem((row[0])))
            self.DataTable.setItem(roww, 1 , QtWidgets.QTableWidgetItem((row[1])))
            self.DataTable.setItem(roww, 2 , QtWidgets.QTableWidgetItem((row[2])))
            self.DataTable.setItem(roww, 3 , QtWidgets.QTableWidgetItem((row[3])))
            self.DataTable.setItem(roww, 4 , QtWidgets.QTableWidgetItem((row[4])))
            self.DataTable.setItem(roww, 5 , QtWidgets.QTableWidgetItem((row[5])))
            self.DataTable.setItem(roww, 6 , QtWidgets.QTableWidgetItem((row[6])))
            self.DataTable.setItem(roww, 7 , QtWidgets.QTableWidgetItem((row[7])))
            self.DataTable.setItem(roww, 8 , QtWidgets.QTableWidgetItem((row[8])))
            roww +=1
        return lists
    def Scrapping(self):
        self.ClearAllData()
        service = Service(executable_path=r'C:\\Users\\DEll\\Desktop\\Study\\DSA\\chromedriver-win64\\chromedriver.exe')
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
                    items_sold = "0"
                    reliability = "0"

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
                self.LoadTableForScrapping()
                return
            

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
        self.LoadTableForScrapping()

        print(f"Scraping complete. Data saved to {output_csv}")
# main

app = QApplication(sys.argv)
window = Mainwindow()
window.show()
sys.exit(app.exec_())