@echo off
cd invoice-generator\InvoiceApp
echo Building Invoice Generator...
mvn clean compile package
echo Build complete!
pause