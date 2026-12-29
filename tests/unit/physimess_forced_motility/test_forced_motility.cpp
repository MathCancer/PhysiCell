// The kick that a stuck PhysiMeSS cell gets must have a uniformly random direction.

#include <cmath>
#include <cstdlib>
#include <iostream>
#include "../../../addons/PhysiMeSS/PhysiMeSS.h"

using namespace PhysiCell;

int main()
{
    initialize_default_cell_definition();
    SeedRandom( 1 );

    // The simulation is not set up here, so the cell is never deleted.
    PhysiMeSS_Cell* pCell = new PhysiMeSS_Cell;
    pCell->phenotype.motility.is_motile = true;
    pCell->phenotype.motility.restrict_to_2D = false;
    pCell->phenotype.motility.migration_speed = 1.0;

    const int n = 20000;
    double mean_square[3] = {0, 0, 0};
    for( int i = 0; i < n; i++ )
    {
        pCell->phenotype.motility.motility_vector.assign( 3, 0.0 );
        pCell->force_update_motility_vector( 0.1 );
        for( int j = 0; j < 3; j++ )
        { mean_square[j] += pow( pCell->phenotype.motility.motility_vector[j], 2 ) / n; }
    }

    // For a uniform direction, the mean of x*x, y*y and z*z is 1/3 each.
    bool ok = true;
    for( int j = 0; j < 3; j++ )
    { ok = ok && fabs( mean_square[j] - 1.0/3.0 ) < 0.02; }

    std::cout << "mean of x*x, y*y, z*z: " << mean_square[0] << " " << mean_square[1] << " "
              << mean_square[2] << " (expected 0.333 each)" << std::endl;
    std::cout << ( ok ? "PASSED" : "FAILED" ) << std::endl;
    std::cout.flush();
    _Exit( ok ? 0 : 1 );
}
