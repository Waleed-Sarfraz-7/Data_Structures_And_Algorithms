def convert_data_to_original_type(table_data):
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

# Example usage:
table_data = [["1", "2", "hello", "4", "5", "6", "7"],
              ["3", "4", "world", "8", "9", "10", "11"],
              ["5", "6", "foo", "12", "13", "14", "15"]]

converted_data = convert_data_to_original_type(table_data)
print(converted_data)