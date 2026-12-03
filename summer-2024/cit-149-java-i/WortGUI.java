import java.awt.Color;
import java.awt.Font;

import javax.swing.BorderFactory;
import javax.swing.ImageIcon;
import javax.swing.JFrame;
import javax.swing.JLabel;
import javax.swing.border.Border;

public class WortGUI {
    //
    private static JFrame frameVar;
    private static ImageIcon imageVar;
    private static JLabel labelVar;
    private static Border labelBorder;

    public static void main(String[]args){
        //
        imageVar = new ImageIcon("SmirkOwlSmall.png"); //create image icon object
        labelBorder = BorderFactory.createLineBorder(new Color(0x383f62)); /*Creates
        a border for any Label that it is assigned to*/

        //--------------------------------------------------------------------
        // JLabel = a GUI display area for a string of text, an image, or both
        

        //make the Label/item in the frame
        labelVar = new JLabel();
        labelVar.setText("WORTWORT TEXT"); //sets a string to the Label
        labelVar.setIcon(imageVar); //assigns a image to the label
        labelVar.setHorizontalTextPosition(JLabel.CENTER); /*set text Left,Center,Right of 
        the image*/
        labelVar.setVerticalTextPosition(JLabel.TOP); //set text to either top,center,bottom

        //costomize the label
        labelVar.setForeground(Color.ORANGE); //sets the color
        labelVar.setFont(new Font("Calibri",/*set to bold/other >>*/Font.PLAIN,20));
        labelVar.setIconTextGap(5); //set gap of text from image
        labelVar.setBackground(Color.black); //sets the label background cover
        labelVar.setOpaque(true); //shows the labelBackground if true
        labelVar.setBorder(labelBorder); //makes a border around the Label
        labelVar.setVerticalAlignment(JLabel.TOP); //changes the position of the label
        labelVar.setHorizontalAlignment(JLabel.CENTER); //similar ^^^

        //---------------------------------------------------
        // JFrame = a GUI window to add components/Labels to.

        //make the frame/window
        frameVar = new JFrame(); //makes a window/frame called frameVar
        frameVar.setTitle("WortWort"); //sets the title of the window/frame
        frameVar.setDefaultCloseOperation(JFrame.EXIT_ON_CLOSE); /*this closes the program 
        when the window is closed, IMPORTANT*/
        //frameVar.setResizable(true); //if you wish to lock the size of the window
        frameVar.setSize(520, 520); /*not needed but it sets the 
        starting/default frame size*/
        frameVar.setVisible(true); //makes frameVar visible
        frameVar.add(labelVar);

        //costomise the frame
        frameVar.setIconImage(imageVar.getImage()); //change the iconPNG of the frame/window
        //frameVar.getContentPane().setBackground(new Color(53,62,79)); 
        /* sets a rgb color to the frame, note: you can also use hex and other color codes*/
         //adds the label to the frame

    }
}
