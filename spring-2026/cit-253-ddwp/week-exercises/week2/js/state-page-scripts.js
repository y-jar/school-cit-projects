// start of js script for class website
// DEV: Park
// NOTE: i am learning js as i go though this. 
//  So im not 100% if there is better ways to do this. 
//  I am adding obvious comments for my own sanity :)

// constants
const ajoinedStates = {
    // List of connected states
    'MN': { name: 'Minnesota', direction: 'north'},
    'WI': { name: 'Wisconsin', direction: 'north east'},
    'IL': { name: 'Illinois', direction: 'east'},
    'MO': { name: 'Missouri', direction: 'south'},
    'NE': { name: 'Nebraska', direction: 'west'},
    'SD': { name: 'South Dakota', direction: 'north west'},
};

// fuction for the call by the button
function state_checker() {
    // start of function

    // constants for base function uses
    const userInput = document.getElementById('stateCode').value.toUpperCase();
    const resultE = document.getElementById('result');
    
    // if statement that "tells the user if that state adjoins Iowa,
    //  and if so the states name and the direction it is relative to Iowa."
    if (ajoinedStates[userInput]) {
        // is ajacent, show
        const state = ajoinedStates[userInput] //sets the value for state to assosiate with user input
        // i like this
        resultE.innerHTML = `${state.name} adjoins Iowa to the ${state.direction}`
    } else {
        //state isnt ajacent
        resultE.innerHTML = `That state doesn't adjoin Iowa`;
    }
}
