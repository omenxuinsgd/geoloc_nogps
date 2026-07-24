using System;
using Windows.Devices.Geolocation;

class Program
{
    static async System.Threading.Tasks.Task Main(string[] args)
    {
        var geolocator = new Geolocator();
        var position = await geolocator.GetGeopositionAsync();

        Console.WriteLine($"Latitude: {position.Coordinate.Point.Position.Latitude}");
        Console.WriteLine($"Longitude: {position.Coordinate.Point.Position.Longitude}");
    }
}
