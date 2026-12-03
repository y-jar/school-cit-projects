///////////////////////////////
/*
project must contain:

    proper use of variables and constants
    loop
    array
    selection (if statement)
    calculation
    input
    output
    comments
    file read/write
    input validation
    error handling
    simple GUI components
    -include a project document that summarizes the purpose and 
theme of project
    -Include a video presentation that provides an overview of 
your project and include this with your project submission. 
Show me how it works and what it does in your code. The length 
of the video is generally 5 minutes and no more than 10.
*/
///////
/*
	Name: park jones
	File Name: Program.cs
	What it does: this program will collect user input to create a list, while having the option to keep 
track of the tasks in a file. additionally the user can start a stop watch to keep track of the time it 
is taking them to complete their created tasks. there are some preventative measures for the user to keep 
them from entering too much text and/or entering no text. i've decided to remove the previous ideas like 
a high score tracker and other miscellaneous functions, due to it making the app more like a mini-game, 
which i don’t want. the goal of this was a tool i would actually use to help organize coding time/task 
management.
*/
///////////////////////////////
namespace Project_JonesPark
{
    internal static class Program
    {
        [STAThread]
        static void Main()
        {
            //guess there isnt a lot to do here
            ApplicationConfiguration.Initialize();
            Application.Run(new TaskForm());
        }
    }
}