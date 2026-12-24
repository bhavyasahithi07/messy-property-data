/** Class names shared by buttons and inputs, so every screen looks the same. */

const button =
  "min-h-11 rounded px-4 font-medium disabled:cursor-not-allowed disabled:opacity-50";

export const mainButton = `${button} bg-blue-700 text-white`;
export const plainButton = `${button} border border-slate-400 bg-white`;
export const dangerButton = `${button} border border-red-700 bg-white text-red-800`;
export const textInput =
  "min-h-11 w-full rounded border border-slate-400 bg-white px-3";
