const wrestlers = [
  "The Titan",
  "Velvet Viper",
  "Neon Nova",
  "Iron Outlaw",
  "Midnight Falcon",
  "Crimson Cyclone",
  "Glacier King",
  "The Oracle"
];

const stipulations = [
  "in a Steel Cage Match",
  "in a Ladder Match",
  "in a Last Wrestler Standing Match",
  "in a No Disqualification Match",
  "for the World Championship"
];

const result = document.getElementById("matchResult");
const button = document.getElementById("bookBtn");

button.addEventListener("click", () => {
  const [a, b] = pickTwo(wrestlers);
  const stipulation = stipulations[Math.floor(Math.random() * stipulations.length)];
  result.textContent = `${a} vs ${b} ${stipulation}!`;
});

function pickTwo(arr) {
  const first = Math.floor(Math.random() * arr.length);
  let second = Math.floor(Math.random() * arr.length);
  while (second === first) {
    second = Math.floor(Math.random() * arr.length);
  }
  return [arr[first], arr[second]];
}
