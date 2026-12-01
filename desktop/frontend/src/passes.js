/** Predict complete passes above a chosen elevation threshold by SGP4 sampling.
 * Rise/set times are linearly interpolated (typically accurate to <45 s for LEO).
 * This is a visualization approximation, not a mission-critical ephemeris.
 */
import { meanPeriod, observerAngles } from './propagation.js';

const sleep = () => new Promise(resolve => setTimeout(resolve, 0));

export async function predictPasses(record, lat, lon, start, hours=48, threshold=10, cancelled=()=>false) {
  const period = meanPeriod(record);
  const stepSeconds = period > 500 ? 120 : 40;
  const count = Math.ceil(hours * 3600 / stepSeconds);
  const result = [];
  const base = start.getTime();
  const elevation = (index) => {
    const time = new Date(base + index * stepSeconds * 1000);
    return observerAngles(record, time, lat, lon)?.elevation ?? -90;
  };
  let previous = elevation(0);
  let passage = null;
  for (let i=1; i<=count; i++) {
    if (cancelled()) return [];
    const current = elevation(i);
    // Fraction of the sample interval at which threshold is crossed.
    const fraction = previous === current ? 1 : Math.max(0,Math.min(1,(threshold-previous)/(current-previous)));
    const cross = new Date(base + ((i-1)+fraction)*stepSeconds*1000).toISOString();
    if (previous < threshold && current >= threshold) {
      passage = {rise:cross, set:null, peak:new Date(base+i*stepSeconds*1000).toISOString(), max_elevation_deg:current};
    }
    if (passage && current > passage.max_elevation_deg) {
      passage.peak = new Date(base+i*stepSeconds*1000).toISOString();
      passage.max_elevation_deg = current;
    }
    if (passage && previous >= threshold && current < threshold) {
      passage.set = cross;
      result.push(passage); passage = null;
      if (result.length >= 8) break;
    }
    previous = current;
    if (i % 250 === 0) await sleep();
  }
  return result;
}
