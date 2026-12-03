/*
    Student: Park Jones
    File Name: script.js
    Date: 11/8/2024
	Notes:
*/
//Global variables
var answer = document.querySelector("#answer p");
var heading = document.querySelector("#answer h2");
function ans1() {
    heading.textContent = "Answer:";
    answer.textContent = "In most cases, baby animals are not orphans. If the baby appears healthy and active, it's likely the parents are nearby.";
}
function ans2() {
    heading.textContent = "Answer";
    answer.textContent = "Rabies symptoms in animals can include excessive drooling, aggression, and erratic behavior. If you suspect an animal has rabies, avoid it and contact animal control."
}
function ans3() {
    heading.textContent = "Answer:";
    answer.textContent = "No, parent birds do not abandon their chicks if humans touch them. It's best to return the bird to its nest or leave it in a safe place.";
}
function ans4() {
    heading.textContent = "Answer:";
    answer.textContent = "To volunteer, you can contact local animal shelters, wildlife rehabilitation centers, or organizations that need help with animal care.";
}

//Hamburger menu function
function menu() {
    var navlinks = document.getElementById("nav-links");
    var menuicon = document.getElementById("icon");
    if (navlinks.style.display === "block") {
        navlinks.style.display = "none";
        menuicon.style.color = "#2a1f14";
    } else {
        navlinks.style.display = "block";
        menuicon.style.color = "#f6eee4";
    }
}