# Park Jones
# CIT 120: Computational Thinking (4236_C0Z1)
# 3/3/2024 as of start
# This program is made to Process the anual tuition fee for over ten years
# i learned about ""{:.2f}".format()" after getting stuck on how to handle
# ^^^the extra decimal values in the total, which i found via youtube.
# i opted to use ":.2f" though, seemed more efficient.

#constants
TUITION_CURRENT = 5000
INTEREST = 0.03
GROWTH_TIME = 10
ITERATION_GROWTH = 1
#/Varibles
current_time = 0
tuition_total = TUITION_CURRENT
interest_fee = 0

#loop, process the tuition until reaches the "GROWTH_TIME"
while current_time <= GROWTH_TIME:
    #skip the initial year
    if current_time == 0:
        print(f"Year {current_time}, current tuition: ${TUITION_CURRENT}")
    else:
        #format and process the data for "tuition_total"
        interest_fee = tuition_total * INTEREST
        tuition_total += interest_fee
        print(f"Year {current_time}, growth: ${tuition_total:.2f}")
    current_time += ITERATION_GROWTH