package com.mycompany.invoiceapp;

import com.itextpdf.kernel.pdf.PdfWriter;
import com.itextpdf.kernel.pdf.PdfDocument;
import com.itextpdf.layout.Document;
import com.itextpdf.layout.element.Paragraph;
import com.itextpdf.layout.element.Table;
import com.itextpdf.layout.element.Cell;
import com.itextpdf.layout.property.TextAlignment;
import com.itextpdf.kernel.colors.ColorConstants;

import com.google.gson.Gson;
import com.google.gson.JsonObject;
import com.google.gson.JsonArray;
import com.google.gson.JsonElement;

import java.io.FileReader;
import java.io.IOException;
import java.text.DecimalFormat;

public class InvoiceAPI {
    
    public static void main(String[] args) {
        if (args.length != 1) {
            System.err.println("Usage: java InvoiceAPI <json_file>");
            System.exit(1);
        }
        
        try {
            generateInvoiceFromJson(args[0]);
            System.out.println("Invoice generated successfully");
        } catch (Exception e) {
            System.err.println("Error: " + e.getMessage());
            System.exit(1);
        }
    }
    
    public static void generateInvoiceFromJson(String jsonFile) throws IOException {
        Gson gson = new Gson();
        JsonObject data = gson.fromJson(new FileReader(jsonFile), JsonObject.class);
        
        String customerName = data.get("customer_name").getAsString();
        String invoiceId = data.get("invoice_id").getAsString();
        String date = data.get("date").getAsString();
        String paymentMethod = data.get("payment_method").getAsString();
        
        double subtotal = data.get("subtotal").getAsDouble();
        double tax = data.get("tax").getAsDouble();
        double total = data.get("total").getAsDouble();
        
        JsonArray items = data.getAsJsonArray("items");
        
        String fileName = "Invoice_" + customerName.replaceAll("[^a-zA-Z0-9]", "_") + "_" + invoiceId + ".pdf";
        
        try (PdfWriter writer = new PdfWriter(fileName);
             PdfDocument pdf = new PdfDocument(writer);
             Document document = new Document(pdf)) {
            
            // Header
            document.add(new Paragraph("INVOICE")
                .setFontSize(24)
                .setBold()
                .setTextAlignment(TextAlignment.CENTER)
                .setMarginBottom(20));
            
            // Invoice details
            document.add(new Paragraph("Invoice ID: " + invoiceId).setBold());
            document.add(new Paragraph("Date: " + date));
            document.add(new Paragraph("Customer: " + customerName));
            document.add(new Paragraph("Payment Method: " + paymentMethod));
            document.add(new Paragraph(" "));
            
            // Items table
            Table table = new Table(4);
            table.setWidth(500);
            
            // Table headers
            table.addHeaderCell(new Cell().add(new Paragraph("Item").setBold()));
            table.addHeaderCell(new Cell().add(new Paragraph("Qty").setBold()));
            table.addHeaderCell(new Cell().add(new Paragraph("Price").setBold()));
            table.addHeaderCell(new Cell().add(new Paragraph("Total").setBold()));
            
            DecimalFormat df = new DecimalFormat("#.##");
            
            // Add items
            for (JsonElement itemElement : items) {
                JsonObject item = itemElement.getAsJsonObject();
                String name = item.get("name").getAsString();
                int quantity = item.get("quantity").getAsInt();
                double price = item.get("price").getAsDouble();
                double itemTotal = quantity * price;
                
                table.addCell(name);
                table.addCell(String.valueOf(quantity));
                table.addCell("₹" + df.format(price));
                table.addCell("₹" + df.format(itemTotal));
            }
            
            document.add(table);
            document.add(new Paragraph(" "));
            
            // Totals
            document.add(new Paragraph("Subtotal: ₹" + df.format(subtotal))
                .setTextAlignment(TextAlignment.RIGHT));
            document.add(new Paragraph("Tax (18%): ₹" + df.format(tax))
                .setTextAlignment(TextAlignment.RIGHT));
            document.add(new Paragraph("Total: ₹" + df.format(total))
                .setBold()
                .setFontSize(14)
                .setTextAlignment(TextAlignment.RIGHT));
            
            document.add(new Paragraph(" "));
            document.add(new Paragraph("Thank you for your business!")
                .setTextAlignment(TextAlignment.CENTER)
                .setItalic());
        }
    }
}