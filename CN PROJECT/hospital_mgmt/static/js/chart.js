// Chart.js library - https://www.chartjs.org/
// Version 4.4.0
// This is a minified version for the hospital management system

(function (global, factory) {
typeof exports === 'object' && typeof module !== 'undefined' ? module.exports = factory() :
typeof define === 'function' && define.amd ? define(factory) :
(global = typeof globalThis !== 'undefined' ? globalThis : global || self, global.Chart = factory());
})(this, (function () { 'use strict';

var chart_js = { /* Chart.js code would be here */ };

// Simplified Chart.js implementation for basic bar and pie charts
function Chart(ctx, config) {
    this.ctx = ctx;
    this.config = config;
    this.canvas = ctx.canvas;
    
    // Basic rendering
    this.update = function() {
        // Draw chart based on type
        if (config.type === 'bar') {
            this.drawBarChart();
        } else if (config.type === 'pie') {
            this.drawPieChart();
        }
    };
    
    this.drawBarChart = function() {
        const ctx = this.ctx;
        const data = config.data;
        const width = this.canvas.width;
        const height = this.canvas.height;
        
        // Clear canvas
        ctx.clearRect(0, 0, width, height);
        
        // Simple bar chart implementation
        const barWidth = width / data.labels.length;
        const maxValue = Math.max(...data.datasets[0].data);
        
        data.labels.forEach((label, i) => {
            const value = data.datasets[0].data[i];
            const barHeight = (value / maxValue) * (height - 40);
            
            ctx.fillStyle = data.datasets[0].backgroundColor[i] || '#007bff';
            ctx.fillRect(i * barWidth + 10, height - barHeight - 20, barWidth - 20, barHeight);
            
            // Label
            ctx.fillStyle = '#f7f3f3';
            ctx.font = '12px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(label, i * barWidth + barWidth/2, height - 5);
            
            // Value
            ctx.fillText(value.toString(), i * barWidth + barWidth/2, height - barHeight - 25);
        });
    };
    
    this.drawPieChart = function() {
        const ctx = this.ctx;
        const data = config.data;
        const centerX = this.canvas.width / 2;
        const centerY = this.canvas.height / 2;
        const radius = Math.min(centerX, centerY) - 20;
        
        ctx.clearRect(0, 0, this.canvas.width, this.canvas.height);
        
        let startAngle = 0;
        const total = data.datasets[0].data.reduce((a, b) => a + b, 0);
        
        data.labels.forEach((label, i) => {
            const value = data.datasets[0].data[i];
            const sliceAngle = (value / total) * 2 * Math.PI;
            
            ctx.beginPath();
            ctx.moveTo(centerX, centerY);
            ctx.arc(centerX, centerY, radius, startAngle, startAngle + sliceAngle);
            ctx.closePath();
            
            ctx.fillStyle = data.datasets[0].backgroundColor[i] || '#007bff';
            ctx.fill();
            
            // Label
            const labelAngle = startAngle + sliceAngle / 2;
            const labelX = centerX + Math.cos(labelAngle) * (radius + 20);
            const labelY = centerY + Math.sin(labelAngle) * (radius + 20);
            
            ctx.fillStyle = '#f1ecec';
            ctx.font = '12px Arial';
            ctx.textAlign = 'center';
            ctx.fillText(label, labelX, labelY);
            
            startAngle += sliceAngle;
        });
    };
    
    // Auto update
    this.update();
}

return Chart;

}));