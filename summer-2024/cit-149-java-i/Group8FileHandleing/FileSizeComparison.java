//
/*
Create a file that contains a line of your favorite song lyric. 
Use a text editor such as Notepad, and save the file. Copy the file contents, 
and paste them into a word-processing program such as Word. Write an application 
called FileSizeComparison that prompts the user for the names of the files and 
displays the sizes of the two files as well as the ratio of their sizes to each other.

    You will not be able to open the .docx files in MindTap.

    The default file path for your project directory is ./.

An example of the program is shown below:

Enter name of text file >> lyric.txt
Enter name of Word file >> lyric.docx
lyric.txt is 37 bytes long
lyric.docx is 11856 bytes long
The text file is 0.31207827260458837% of the size of the Word file

*/
//

import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Scanner;

public class FileSizeComparison {
    public static void main(String[]args){
        //
        Scanner scannerVar=new Scanner(System.in);

        //enter file name
        //txt file
        String txtFileName;
        System.out.print("Enter name of text file >> ");
        txtFileName=scannerVar.nextLine();
        Path txtFilePath= Paths.get(txtFileName);//get file path
        Path txtFileFullPath= txtFilePath.toAbsolutePath();
        //word file
        String wordFileName;
        System.out.print("Enter name of word file >> ");
        wordFileName=scannerVar.nextLine();
        Path wordFilePath=Paths.get(wordFileName);
        Path wordFileFullPath=wordFilePath.toAbsolutePath();
        scannerVar.close();

        //System.out.println("full path is:"+fullPath.toString());
        //System.out.println("other path is:"+filePath.toString());

        
        try{
            //check if file exists... >:(
            if(Files.exists(txtFileFullPath)&&Files.exists(wordFileFullPath)){
                //
                //txt file first print
                long txtFileSize= txtFileFullPath.toFile().length();//get byte length
                System.out.println(txtFileFullPath.getFileName().toString()+" is "
                +txtFileSize+" bytes long");//print size

                //word doc file second
                long wordFileSize= wordFileFullPath.toFile().length();//get byte length
                System.out.println(wordFileFullPath.getFileName().toString()+" is "
                +wordFileSize+" bytes long");//print size

                //compare and find ratio of their sizes in %
                double ratio= (double)txtFileSize/wordFileSize*100;//find the ratio
                System.out.println("the text file is "+ratio+"% of the size of the word file");
            }else{
                System.out.println(txtFileName+" or "+wordFileName+" does not 'exist'");
            }
        }catch(Exception holderVar){
            //
            System.out.println("Error reading file attributes: "+holderVar.getMessage());
        }
    }//end of main
}
