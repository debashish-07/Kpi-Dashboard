import { differenceInDays, parseISO, isWithinInterval, startOfDay, endOfDay, format } from 'date-fns';

// Helper to check if a date is in a range
const isDateInInterval = (dateStr, start, end) => {
  if (!dateStr) return false;
  const date = parseISO(dateStr);
  return isWithinInterval(date, { start: startOfDay(start), end: endOfDay(end) });
};

// Work Order Ageing
export const calculateWorkOrderAgeing = (workOrders, startDate, endDate) => {
  const relevantOrders = workOrders.filter(order =>
    isDateInInterval(order.actual_end_date || order.actualEndDate, startDate, endDate)
  );

  if (relevantOrders.length === 0) return null;

  const totalAgeing = relevantOrders.reduce((sum, order) => {
    const start = parseISO(order.actual_start_date || order.actualStartDate);
    const end = parseISO(order.actual_end_date || order.actualEndDate);
    const days = differenceInDays(end, start);
    return sum + (days > 0 ? days : 0);
  }, 0);

  return (totalAgeing / relevantOrders.length).toFixed(1);
};

// On Time Delivery %
export const calculateOnTimeDelivery = (salesOrders, startDate, endDate) => {
  // Logic: Actual Delivery <= Promised Delivery
  // CSV fields: actual_delivery_date, delivery_date
  // State fields: statusChangeDate, deliveryDate

  const relevantOrders = salesOrders.filter(order => {
    // We filter by the "Actual Delivery Date" (completion date) usually for reporting
    const actualDate = order.actual_delivery_date || order.statusChangeDate;
    return isDateInInterval(actualDate, startDate, endDate);
  });

  if (relevantOrders.length === 0) return null;

  const onTimeCount = relevantOrders.reduce((count, order) => {
    const promised = parseISO(order.delivery_date || order.deliveryDate);
    const actual = parseISO(order.actual_delivery_date || order.statusChangeDate);

    // On Time if Actual <= Promised
    // differenceInDays(actual, promised) <= 0
    const diff = differenceInDays(actual, promised);
    return count + (diff <= 0 ? 1 : 0);
  }, 0);

  return ((onTimeCount / relevantOrders.length) * 100).toFixed(1);
};

export const getQuarterDates = (year) => {
  return [
    { name: 'Q1', start: new Date(year, 0, 1), end: new Date(year, 2, 31) },
    { name: 'Q2', start: new Date(year, 3, 1), end: new Date(year, 5, 30) },
    { name: 'Q3', start: new Date(year, 6, 1), end: new Date(year, 8, 30) },
    { name: 'Q4', start: new Date(year, 9, 1), end: new Date(year, 11, 31) },
  ];
};

export const getMonthDates = (year) => {
  const months = [];
  for (let i = 0; i < 12; i++) {
    const start = new Date(year, i, 1);
    const end = new Date(year, i + 1, 0); // Last day of month
    months.push({ name: format(start, 'MMM-yy'), start, end });
  }
  return months;
};


