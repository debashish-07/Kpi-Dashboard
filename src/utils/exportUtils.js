import html2canvas from 'html2canvas';
import jsPDF from 'jspdf';

/**
 * Exports a specific HTML element to PDF.
 * @param {string} elementId - The ID of the DOM element to capture.
 * @param {string} filename - The output filename (e.g., 'dashboard.pdf').
 */
export const exportToPDF = async (elementId, filename = 'report.pdf') => {
    const element = document.getElementById(elementId);
    if (!element) {
        console.error(`Element with id ${elementId} not found`);
        return;
    }

    try {
        const canvas = await html2canvas(element, {
            scale: 2, // Check visual quality
            useCORS: true,
            logging: false,
            backgroundColor: '#f8fafc' // Match slate-50 background usually
        });

        const imgData = canvas.toDataURL('image/png');
        const pdf = new jsPDF({
            orientation: 'landscape',
            unit: 'px',
            format: [canvas.width, canvas.height]
        });

        pdf.addImage(imgData, 'PNG', 0, 0, canvas.width, canvas.height);
        pdf.save(filename);
    } catch (err) {
        console.error('PDF Export Failed:', err);
        alert('Failed to generate PDF. check console.');
    }
};

/**
 * Exports an array of objects to CSV.
 * @param {Array} data - Array of objects.
 * @param {string} filename - Output filename.
 */
export const exportToCSV = (data, filename = 'data.csv') => {
    if (!data || !data.length) {
        alert("No data to export");
        return;
    }

    // Extract headers
    const headers = Object.keys(data[0]);

    // Build CSV string
    const csvContent = [
        headers.join(','), // Header row
        ...data.map(row =>
            headers.map(fieldName => {
                const val = row[fieldName];
                return JSON.stringify(val === null || val === undefined ? '' : val); // Handle quotes/commas
            }).join(',')
        )
    ].join('\n');

    // Create Download Link
    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const link = document.createElement('a');
    link.href = url;
    link.setAttribute('download', filename);
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
};
