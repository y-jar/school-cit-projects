# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/30/2024 as of start
# This program is made to process inventory from a file called ABC_Inventory.txt

def file_process():
    inv_list = []
    #get file data
    with open('ABC_Inventory.txt', 'r') as abc_file:
        #print list & add all items to the list
        print("full inventory: ")
        for num_index in abc_file:
            print(num_index.strip())
            inv_list.append(num_index.strip())
    #
    inv_sum = 0
    for pre_index in range(6):
        #add the numbers in list to 'inv_sum'
        inv_sum += float(inv_list[3*pre_index+2])
        #test: print(inv_sum)
    #find average via sum
    av_listprice = inv_sum/6
    return av_listprice
        
def main():
    #print and call file_process 'ABC_Inventory.txt'
    av_listprice = file_process()
    #output file data
    print(f'your average price is {av_listprice}')

main()

