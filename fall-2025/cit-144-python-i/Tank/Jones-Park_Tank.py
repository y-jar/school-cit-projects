# Program name: Jones-Park_Tank.py
# Date / version / revision: 11/27/25 2 0
# Programmer(s): Park


# What the program does: This program takes the input 
#   for height and radius of the user's chosen sample of 
#   a cylender and then displays the volume in cubic feet 
#   and gallons, and displays the weight if it were water 
#   in pounds. and lastly it will also display the top 
#   surface area and cylidrycal surface area and add them 
#   together and show that result.
# Expected inputs:two values that are digits, does accept 
#   decimal values
# Outputs: clean output of what to enter, and after displays 
#   the results of the calculations
# Limitations:it doesnt calculate the actual total surface 
#   area(which makes sense if its a thing to paint)
# Dependencies: math lib
# Included Classes and Functions: class Tank(getVoluFeet,
#   getVoluGallons,getWaterInPounds,getSurfaceOfTop
#   getSurfaceOfsides,getTotalSurfaceArea) and Main(getInput,main)
# Results of testing: it all works with correct results acording 
#   to my validation methods(for more explanation, refer to the testing document) :)
# Other:

# ====================================================
import math
# ====================================================

# class for tank
class Tank:
    # start of tank

    # constants
    CUBIC_FEET_TO_GALLONS = 7.48052  # 7.48052 gallons per cubic foot
    POUNDS_PER_GALLON = 8.34 # 8.34 Pounds per Gallon

    # 
    # contructor, can take args from Main.getInput
    def __init__(self,height,radius):
        # sets the attributes of the class
        self.__valHeight=height 
        self.__valRadius=radius
        pass

    # 
    # method to return a volume result
    def getVoluFeet(self):
        # math stuff: π * r² * h = volume
        # the result(volume of the tank object) in cubic feet
        return math.pi * (self.__valRadius ** 2) * self.__valHeight
    
    # 
    # method to return the volume in gallons
    def getVoluGallons(self):
        # calcs the vol in feet, the returns in gallons
        cubicFeet=self.getVoluFeet()
        return cubicFeet * self.CUBIC_FEET_TO_GALLONS
    
    # 
    # method to return the total weight of the water in pounds
    def getWaterInPounds(self):
        # calcs the pounds of the total volume if full, and returns it
        gallons = self.getVoluGallons()
        return gallons*self.POUNDS_PER_GALLON
    
    # 
    # method to return the surface of the top(sqr Feet)
    def getSurfaceOfTop(self):
        # calcs the the surface of the top and returns it
        # the math: π * r²
        return math.pi * (self.__valRadius**2)
    
    # 
    # method to return the surface of the surface outside of the tank(sqr feet)
    def getSurfaceOfsides(self):
        # this calcs the cylindrical* surface area in sqr feet, math hurts
        # the math: 2 * π * r * h
        return 2 * math.pi * self.__valRadius * self.__valHeight
    
    # 
    # method to return the surface of both the top and ouside sides(sqr feet)
    def getTotalSurfaceArea(self):
        # the math, now this i get: top plus sides かこういい(̿▀̿‿ ̿▀̿ ̿)
        return self.getSurfaceOfTop() + self.getSurfaceOfsides()


    # end of Tank class 
# ====================================================
#                    「Bottom of Tank」
# ====================================================

# Main
class Main:
    # start of main

    # 
    # method that prompts user for height, and radius with simple input validation:
    def getInput():
        # prompts:
        while True:
            try:
                # each var will be sent as args to a tank object
                userInputH=float(input("Enter height>>"))
                userInputR=float(input("Enter Radius>>"))

                # Validate positive values
                if userInputH <= 0 or userInputR <= 0:
                    print("Height and radius must be positive numbers!")
                    continue

                # returns if user passed the check
                return userInputH,userInputR
            except ValueError:
                print("Invalid character, try again!")
    # 
    # main method
    def main():
        # welcome user
        print("=" * 50)
        print("               TANK CALCULATOR :)")
        print("=" * 50)
        print("Hello, to get the total volume, weight, and surface-")
        print(" areas of a 'tank', we will need you to enter the Height")
        print(" and Radius(In Feet)!")

        # get user input
        height, radius=Main.getInput()
        # make a tank obj
        objTank=Tank(height,radius)

        # print results:
        print("\n")
        print("=" * 50)
        print("                     DONE!")
        print("=" * 50)
        print("                 The results:")
        # 
        # volume mesurments:
        print(f"The Volume (Cubic Feet):     {objTank.getVoluFeet():.2f} ft³")
        print(f"The Volume (gallons):        {objTank.getVoluGallons():.2f} gal")
        # 
        # weight results
        print(f"The weight of Volume(pounds):{objTank.getWaterInPounds():.2f} lbs")
        # 
        # Surface Area Results
        print(f"The top Surface(Sqr Feet):   {objTank.getSurfaceOfTop():.2f} ft²")
        print(f"The cylindrical surface:     {objTank.getSurfaceOfsides():.2f} ft²")
        print(f"The total surfrace area:     {objTank.getTotalSurfaceArea():.2f} ft²")
        print("=" * 50)
        print("                     BYE!")
        print("=" * 50)

    # end of Main

if __name__ == "__main__":
    Main.main()