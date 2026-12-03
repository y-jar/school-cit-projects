//
/*
Create a file using any word-processing program or text editor. Write an 
application called FileStatistics that prompts the user for the filename and 
displays the file’s path, name, folder, size, and time of last modification.

    The default file path for your project directory is ./.

An example of the program is shown below:

Enter file name >> example.txt
Path is ./example.txt
File name is example.txt
Folder name is workspace
File's size is 447
File's creation time is 2021-10-18T17:26:21.224324Z

*/
//


import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.attribute.BasicFileAttributes;
import java.util.Scanner;

public class FileStatistics {
    //
    public static void main(String[]args){
        //
        Scanner scannerVar=new Scanner(System.in);

        //enter file name
        String fileName;
        System.out.print("Enter file name >> ");
        fileName=scannerVar.nextLine();
        Path filePath= Paths.get(fileName);//get file path
        Path fullPath= filePath.toAbsolutePath();
        scannerVar.close();

        //System.out.println("full path is:"+fullPath.toString());
        //System.out.println("other path is:"+filePath.toString());

        
        try{
            //check if file exists... >:(
            if(Files.exists(fullPath)){
                //
                BasicFileAttributes attr =Files.readAttributes
                (fullPath, BasicFileAttributes.class);

                Path parenPath=fullPath.getParent();

                System.out.println("Path is "+fullPath);
                System.out.println("File name is "+filePath.getFileName().toString());
                System.out.println("Folder name is "+ parenPath.getFileName().toString());
                System.out.println("File size is "+attr.size());
                System.out.println("File's creation time is "+attr.creationTime());
            }else{
                System.out.println(fileName+" does not exist");
            }
        }catch(IOException holderVar){
            //
            System.out.println("Error reading file attributes: "+holderVar.getMessage());
        }

        //
    }//end of:
}
