1

   Abaqus 2023                                  Date 30-Nov-2026   Time 03:57:10
   For use by SEOUL NATIONAL UNIVERSITY under license from Dassault Systemes or its subsidiary.

                                                                                 
                                                                                 
 STEP    1     INCREMENT     1     STEP TIME    0.00    


                        S T E P       1     D Y N A M I C   A N A L Y S I S - I M P L I C I T  I N T E G R A T I O N


                                                                                          

          DYNAMIC APPLICATION PACKED SCHEME IS                 QUASI-STATIC        
          BACKWARD EULER (BWE) TIME INTEGRATOR IS USED

     AUTOMATIC TIME CONTROL WITH -
          A SUGGESTED INITIAL TIME INCREMENT OF                1.000E-03
          AND A TOTAL TIME PERIOD OF                            1.00    
          THE MINIMUM TIME INCREMENT ALLOWED IS                1.000E-08
          THE MAXIMUM TIME INCREMENT ALLOWED IS                 1.00    

          THE HALF-INCREMENT RESIDUALS WILL NOT BE CALCULATED

          INITIAL ACCELERATIONS WILL NOT BE CALCULATED
          AGGRESSIVE   TIME INCREMENTATION IS USED
          STEP AMPLITUDE IS                                    RAMP

 CONVERGENCE TOLERANCE PARAMETERS FOR FORCE    
     CRITERION FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR DISP.    CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE FORCE     NORM                      0.250    
     ALTERNATE CRIT. FOR RESIDUAL FORCE     FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO FORCE     RELATIVE TO TIME AVRG. FORCE         1.000E-05
     CRITERION FOR RESIDUAL FORCE     WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR DISP.    CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL FORCE     FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO FORCE     REL. TO TIME AVRG. MAX. FORCE        1.000E-05
     CRITERION FOR ZERO DISP.    RELATIVE TO CHARACTERISTIC LENGTH     1.000E-08

 CONVERGENCE TOLERANCE PARAMETERS FOR MOMENT   
     CRITERION FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM          5.000E-03
     CRITERION FOR ROTATION CORRECTION IN A NONLINEAR PROBLEM          1.000E-02
 *** USER DEFINED VALUE OF AVERAGE MOMENT    NORM                      2.000E-02
     ALTERNATE CRIT. FOR RESIDUAL MOMENT    FOR A NONLINEAR PROBLEM    2.000E-02
     CRITERION FOR ZERO MOMENT    RELATIVE TO TIME AVRG. MOMENT        1.000E-05
     CRITERION FOR RESIDUAL MOMENT    WHEN THERE IS ZERO FLUX          1.000E-05
     CRITERION FOR ROTATION CORRECTION WHEN THERE IS ZERO FLUX         1.000E-03
     CRITERION FOR RESIDUAL MOMENT    FOR A LINEAR INCREMENT           1.000E-08
     FIELD CONVERSION RATIO                                             1.00    
     CRITERION FOR ZERO MOMENT    REL. TO TIME AVRG. MAX. MOMENT       1.000E-05

     VOLUMETRIC STRAIN COMPATIBILITY TOLERANCE FOR HYBRID SOLIDS       1.000E-05
     AXIAL STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS             1.000E-05
     TRANS. SHEAR STRAIN COMPATIBILITY TOLERANCE FOR HYBRID BEAMS      1.000E-05
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P>P0          5.000E-03
     SOFT CONTACT CONSTRAINT COMPATIBILITY TOLERANCE FOR P=0.0         0.100    
     CONTACT FORCE ERROR TOLERANCE FOR CONVERT SDI=YES                 1.00    
     DISPLACEMENT COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS           1.000E-05
     ROTATION COMPATIBILITY TOLERANCE FOR DCOUP ELEMENTS               1.000E-05

 *** INDICATES USE OF NON-DEFAULT CONVERGENCE TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

 EQUILIBRIUM WILL BE CHECKED FOR SEVERE DISCONTINUITY ITERATIONS

 TIME INCREMENTATION CONTROL PARAMETERS:
     FIRST EQUILIBRIUM ITERATION FOR CONSECUTIVE DIVERGENCE CHECK              4
     EQUILIBRIUM ITERATION AT WHICH LOG. CONVERGENCE RATE CHECK BEGINS         8
     EQUILIBRIUM ITERATION AFTER WHICH ALTERNATE RESIDUAL IS USED              9
     MAXIMUM EQUILIBRIUM ITERATIONS ALLOWED                                   16
     EQUILIBRIUM ITERATION COUNT FOR CUT-BACK IN NEXT INCREMENT               10
     MAXIMUM EQUILIB. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      4
     MAXIMUM ITERATIONS FOR SEVERE DISCONTINUITIES                            50
     MAXIMUM ATTEMPTS ALLOWED IN AN INCREMENT                                  5
     MAXIMUM DISCON. ITERS IN TWO INCREMENTS FOR TIME INCREMENT INCREASE      50
     MAXIMUM CONTACT AUGMENTATIONS FOR *SURFACE BEHAVIOR,AUGMENTED LAGRANGE   50
     CUT-BACK FACTOR AFTER DIVERGENCE                                 0.2500    
     CUT-BACK FACTOR FOR TOO SLOW CONVERGENCE                         0.5000    
     CUT-BACK FACTOR AFTER TOO MANY EQUILIBRIUM ITERATIONS            0.7500    
     CUT-BACK FACTOR AFTER TOO MANY SEVERE DISCONTINUITY ITERATIONS   0.2500    
     CUT-BACK FACTOR AFTER PROBLEMS IN ELEMENT ASSEMBLY               0.2500    
     INCREASE FACTOR AFTER TWO INCREMENTS THAT CONVERGE QUICKLY        1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED                       1.500    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DYNAMICS)            1.250    
     MAX. TIME INCREMENT INCREASE FACTOR ALLOWED (DIFFUSION)           2.000    
     MINIMUM TIME INCREMENT RATIO FOR EXTRAPOLATION TO OCCUR          0.1000    
     MAX. RATIO OF TIME INCREMENT TO STABILITY LIMIT                   1.000    
     FRACTION OF STABILITY LIMIT FOR NEW TIME INCREMENT               0.9500    
     TIME INCREMENT INCREASE FACTOR BEFORE A TIME POINT                1.000    
     GLOBAL STABILIZATION CONTROL IS NOT USED

          PRINT OF INCREMENT NUMBER, TIME, ETC., EVERY    1  INCREMENTS

 LINE SEARCH TOLERANCE PARAMETERS:
 *** MAXIMUM NUMBER OF ZERO-FINDING ITERATIONS                                 5
     MAXIMUM CORRECTION SCALE FACTOR                                    1.00    
     MINIMUM CORRECTION SCALE FACTOR                                   1.000E-04
     RESIDUAL REDUCTION FACTOR TO END LINE SEARCHING                   0.250    
     RATIO OF NEW TO OLD SCALE FACTORS TO END LINE SEARCHING           0.100    

 *** INDICATES USE OF NON-DEFAULT LINE SEARCH TOLERANCE PARAMETER
     SELECTED WITH *CONTROLS

     THE MAXIMUM NUMBER OF INCREMENTS IN THIS STEP IS                     300

          LARGE DISPLACEMENT THEORY WILL BE USED

          UNSYMMETRIC MATRIX STORAGE AND SOLUTION WILL BE USED

     LINEAR EXTRAPOLATION WILL BE USED

     CHARACTERISTIC ELEMENT LENGTH      4.52    

     DETAILS REGARDING ACTUAL SOLUTION WAVEFRONT REQUESTED

     DETAILED OUTPUT OF DIAGNOSTICS TO DATABASE REQUESTED

     PRINT OF INCREMENT NUMBER, TIME, ETC., TO THE MESSAGE FILE EVERY     1  INCREMENTS

     ELEMENT OPERATIONS WILL BE CARRIED OUT IN PARALLEL USING   2 THREADS ON 1 DOMAIN

     PARALLEL CONTACT TRACKING ENABLED


     COLLECTING MODEL CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS

     COLLECTING STEP CONSTRAINT INFORMATION FOR OVERCONSTRAINT CHECKS


  INCREMENT     1 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
     INITIAL ELEMENT LOAD BALANCE
            DOMAIN    1     THREAD    NUMBER OF ELEMENTS
                              1            819
                              2            928

 ***WARNING: THERE ARE 2 UNCONNECTED REGIONS IN THE MODEL.

 ***NOTE: SFM TYPE SURFACE ELEMENTS USED TO DEFINE CONTACT SURFACES NOT PART OF 
          A RIGID BODY MAY INCREASE THE NUMBER OR UNCONNECTED REGIONS REPORTED.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.509e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.281       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.246E+03   AT NODE        217   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.219E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        7.219E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      164.       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.300E-04   AT NODE        710   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.776E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.776E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      5.352E-03   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             -26.9       AT NODE        129   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.710E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.246E-03   AT NODE        217   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      1.45       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.116E-06   AT NODE        146   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.692E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.804E-04   AT NODE       1370   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -6.724E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      2.640E-03   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             9.124E-08   AT NODE       1278   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.714E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.907E-05   AT NODE       1439   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                     7.065E-03   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.445E-09   AT NODE       1208   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.693E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -7.530E-06   AT NODE       1099   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  1.000E-03
 STEP TIME COMPLETED       1.000E-03,  TOTAL TIME COMPLETED        1.000E-03


  INCREMENT     2 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.000E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      1.411E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.955E-07   AT NODE        200   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.588E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.258E-04   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -2.793E-08
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     3.749E-02   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.721E-07   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.662E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.097E-05   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -2.216E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.500E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.000E-03,  FRACTION OF STEP COMPLETED  2.000E-03
 STEP TIME COMPLETED       2.000E-03,  TOTAL TIME COMPLETED        2.000E-03


  INCREMENT     3 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.500E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      2.471E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.868E-06   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.655E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.276E-04   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -8.057E-08
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     6.407E-02   USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            5.263E-07   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.437E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.608E-05   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -6.822E-08
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.250E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.500E-03,  FRACTION OF STEP COMPLETED  3.500E-03
 STEP TIME COMPLETED       3.500E-03,  TOTAL TIME COMPLETED        3.500E-03


  INCREMENT     4 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.250E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      4.058E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.331E-05   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.399E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.941E-04   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -3.787E-07
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.103       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.064E-06   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -3.534E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.219E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    2.693E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.375E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.250E-03,  FRACTION OF STEP COMPLETED  5.750E-03
 STEP TIME COMPLETED       5.750E-03,  TOTAL TIME COMPLETED        5.750E-03


  INCREMENT     5 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.375E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      6.446E-02   USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.935E-05   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         1.993E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.048E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -1.711E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.160       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.945E-06   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -5.042E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.592E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.037E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    5.063E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.375E-03,  FRACTION OF STEP COMPLETED  9.125E-03
 STEP TIME COMPLETED       9.125E-03,  TOTAL TIME COMPLETED        9.125E-03


  INCREMENT     6 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.063E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.100       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -2.515E-04   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         2.774E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.161E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -7.389E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.246       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.976E-05   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -7.026E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.362E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    3.882E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    7.594E-03

 ITERATION SUMMARY FOR THE INCREMENT:   1 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  1 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.063E-03,  FRACTION OF STEP COMPLETED  1.419E-02
 STEP TIME COMPLETED       1.419E-02,  TOTAL TIME COMPLETED        1.419E-02


  INCREMENT     7 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  7.594E-03
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.154       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.841E-04   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.734E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.274E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -2.966E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.376       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.056E-04   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -9.475E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.065E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.154       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             2.038E-06   AT NODE        707   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         3.753E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        1.895E-04   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                     0.376       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.006E-07   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -9.522E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -4.748E-05   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    1.139E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  7.594E-03,  FRACTION OF STEP COMPLETED  2.178E-02
 STEP TIME COMPLETED       2.178E-02,  TOTAL TIME COMPLETED        2.178E-02


  INCREMENT     8 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.139E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.235       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.880E-03   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.783E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.464E-03   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     0.567       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.689E-04   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.216E-02   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.122E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.235       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             1.566E-05   AT NODE        707   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         4.835E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.263E-04   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION    2.125E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.567       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            6.390E-07   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.229E-02   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.322E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION   -2.290E-07
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    1.709E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.139E-02,  FRACTION OF STEP COMPLETED  3.317E-02
 STEP TIME COMPLETED       3.317E-02,  TOTAL TIME COMPLETED        3.317E-02


  INCREMENT     9 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  1.709E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.356       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.176E-02   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         5.786E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.466E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                     0.855       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.052E-03   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.473E-02   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     3.707E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.356       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             8.540E-05   AT NODE        707   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         5.908E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.299E-03   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION    9.428E-06
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                     0.855       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.280E-06   AT NODE        710   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.504E-02   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.105E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.263E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    2.563E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  1.709E-02,  FRACTION OF STEP COMPLETED  5.026E-02
 STEP TIME COMPLETED       5.026E-02,  TOTAL TIME COMPLETED        5.026E-02


  INCREMENT    10 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  2.563E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.538       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.021E-02   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.553E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.332E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      1.28       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            2.548E-03   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.687E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     5.963E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =  0.10000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.538       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.751E-04   AT NODE        890   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.788E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -2.853E-03   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF DISP.    CORRECTION   -3.543E-05
 FORCE     EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 AVERAGE MOMENT                      1.28       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.051E-05   AT NODE        710   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.738E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -6.460E-04   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    5.200E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
          TIME INCREMENT MAY NOW INCREASE TO    3.844E-02

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  2.563E-02,  FRACTION OF STEP COMPLETED  7.589E-02
 STEP TIME COMPLETED       7.589E-02,  TOTAL TIME COMPLETED        7.589E-02


  INCREMENT    11 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  3.844E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                      0.811       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -6.147E-02   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.006E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.294E-02   AT NODE        708   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      1.90       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.940E-03   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.864E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     8.549E-03   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                      0.810       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.259E-03   AT NODE        890   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.435E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.342E-03   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      1.90       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -6.779E-05   AT NODE        710   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.955E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.213E-03   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.664E-05
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                      0.810       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             3.030E-07   AT NODE       1472   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.437E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -3.131E-05   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      1.90       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -3.491E-07   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.956E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -8.225E-06   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    5.767E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  3.844E-02,  FRACTION OF STEP COMPLETED  0.114    
 STEP TIME COMPLETED       0.114    ,  TOTAL TIME COMPLETED        0.114    


  INCREMENT    12 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  5.767E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.22       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -9.702E-02   AT NODE        710   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         6.983E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.173E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      2.80       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            7.517E-03   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.963E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.082E-02   AT NODE        711   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.22       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.271E-03   AT NODE        806   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.651E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -8.418E-03   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      2.81       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.717E-04   AT NODE        803   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.104E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.017E-03   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       1.22       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -1.120E-06   AT NODE        807   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         7.655E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -7.624E-05   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      2.81       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -1.191E-06   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.105E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.057E-05   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    8.650E-02

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  5.767E-02,  FRACTION OF STEP COMPLETED  0.172    
 STEP TIME COMPLETED       0.172    ,  TOTAL TIME COMPLETED        0.172    


  INCREMENT    13 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  8.650E-02
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       1.82       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.124       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.260E-02   AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.        4.869E-02   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      4.11       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            9.362E-03   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.021E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.243E-02   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       1.82       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             6.235E-03   AT NODE        803   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.445E-02   AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.115E-02   AT NODE       1492   DOF  2
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      4.12       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            3.275E-04   AT NODE        803   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.209E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.807E-03   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       1.82       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -3.071E-06   AT NODE        802   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         9.445E-02   AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.201E-04   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      4.12       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -2.772E-06   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.210E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.313E-05   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.130    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  8.650E-02,  FRACTION OF STEP COMPLETED  0.258    
 STEP TIME COMPLETED       0.258    ,  TOTAL TIME COMPLETED        0.258    


  INCREMENT    14 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.130    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       2.73       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -0.136       AT NODE        796   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.130       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.105E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      6.04       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.154E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.095E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.334E-02   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       2.72       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             8.310E-03   AT NODE        803   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.132       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.290E-02   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      6.04       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            4.391E-04   AT NODE        803   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.316E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.302E-03   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.824e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       2.72       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -5.853E-06   AT NODE        802   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.132       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.262E-04   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      6.04       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.578E-06   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.317E-02   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.483E-05   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.195    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.130    ,  FRACTION OF STEP COMPLETED  0.388    
 STEP TIME COMPLETED       0.388    ,  TOTAL TIME COMPLETED        0.388    


  INCREMENT    15 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.195    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       4.07       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.138       AT NODE       1045   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.186       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.997E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      9.01       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.344E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.329E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.342E-02   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       4.07       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -8.779E-03   AT NODE        919   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.189       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.314E-02   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      9.02       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.040E-04   AT NODE        919   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.504E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.331E-03   AT NODE        802   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.20000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.20000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       4.07       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.864E-06   AT NODE        802   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.189       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -9.449E-05   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      9.02       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.697E-06   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.504E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -2.603E-05   AT NODE        801   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED
          TIME INCREMENT MAY NOW INCREASE TO    0.292    

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.195    ,  FRACTION OF STEP COMPLETED  0.583    
 STEP TIME COMPLETED       0.583    ,  TOTAL TIME COMPLETED        0.583    


  INCREMENT    16 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.292    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       6.08       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             0.152       AT NODE       1045   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.273       AT NODE       1429   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -4.462E-02   AT NODE        794   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      13.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.632E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.775E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     1.247E-02   AT NODE        797   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       6.08       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             8.625E-03   AT NODE       1181   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.276       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -1.171E-02   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      13.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -4.881E-04   AT NODE        919   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.956E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -3.292E-03   AT NODE        801   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =   0.0000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =   0.0000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     3


 AVERAGE FORCE                       6.08       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -7.497E-06   AT NODE        802   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.275       AT NODE        811   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.234E-05   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      13.3       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -5.588E-06   AT NODE        808   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -2.956E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.585E-05   AT NODE        801   DOF  6
   INSTANCE: PART-2-1                                                                        
          THE MOMENT    EQUILIBRIUM EQUATIONS HAVE CONVERGED

 ITERATION SUMMARY FOR THE INCREMENT:   3 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  3 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.292    ,  FRACTION OF STEP COMPLETED  0.875    
 STEP TIME COMPLETED       0.875    ,  TOTAL TIME COMPLETED        0.875    


  INCREMENT    17 STARTS. ATTEMPT NUMBER  1, TIME INCREMENT  0.125    
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            0

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     1


 AVERAGE FORCE                       6.94       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE             7.108E-03   AT NODE        133   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.117       AT NODE       1429   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -6.616E-03   AT NODE        795   DOF  1
   INSTANCE: PART-2-1                                                                        
          FORCE     EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.

 AVERAGE MOMENT                      15.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT            1.366E-03   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.086E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION     2.185E-03   AT NODE        712   DOF  6
   INSTANCE: PART-2-1                                                                        
          MOMENT    EQUILIBRIUM NOT ACHIEVED WITHIN TOLERANCE.
 
	UNSYMMETRIC DIRECT SPARSE SOLVER RUNNING ON
 	1 HOST:        1 MPI RANK  x 2 THREADS
 	NUMBER OF EQUATIONS:     4653
 	NUMBER OF RHS:           1
 	NUMBER OF FLOPS:         1.736e+06

     CHECK POINT  START OF SOLVER     

     CHECK POINT  END OF SOLVER       

       ELAPSED USER TIME (SEC)      =  0.10000    
       ELAPSED SYSTEM TIME (SEC)    =   0.0000    
       ELAPSED TOTAL CPU TIME (SEC) =  0.10000    
       ELAPSED WALLCLOCK TIME (SEC) =            1

               CONVERGENCE CHECKS FOR EQUILIBRIUM ITERATION     2


 AVERAGE FORCE                       6.94       USER DEF. NORM        0.250    
 LARGEST RESIDUAL FORCE            -4.676E-05   AT NODE        214   DOF  1
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF DISP.         0.117       AT NODE       1429   DOF  2
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO DISP.       -5.738E-04   AT NODE        805   DOF  1
   INSTANCE: PART-2-1                                                                        
          THE FORCE     EQUILIBRIUM EQUATIONS HAVE CONVERGED

 AVERAGE MOMENT                      15.5       USER DEF. NORM        2.000E-02
 LARGEST RESIDUAL MOMENT           -7.743E-06   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST INCREMENT OF ROTATION     -1.097E-02   AT NODE       1045   DOF  6
   INSTANCE: PART-2-1                                                                        
 LARGEST CORRECTION TO ROTATION    -1.801E-04   AT NODE        801   DOF  6
   INSTANCE: PART-2-1                                                                        
 ESTIMATE OF ROTATION CORRECTION    1.021E-06
 MOMENT    EQUILIB. ACCEPTED BASED ON SMALL RESIDUAL AND ESTIMATED CORRECTION

 ITERATION SUMMARY FOR THE INCREMENT:   2 TOTAL ITERATIONS, OF WHICH
   0 ARE SEVERE DISCONTINUITY ITERATIONS AND  2 ARE EQUILIBRIUM ITERATIONS.

 TIME INCREMENT COMPLETED  0.125    ,  FRACTION OF STEP COMPLETED   1.00    
 STEP TIME COMPLETED        1.00    ,  TOTAL TIME COMPLETED         1.00    

     RESTART INFORMATION WRITTEN IN STEP   1  AFTER INCREMENT    17


          THE ANALYSIS HAS BEEN COMPLETED



     ANALYSIS SUMMARY:
     TOTAL OF         17  INCREMENTS
                       0  CUTBACKS IN AUTOMATIC INCREMENTATION
                      36  ITERATIONS INCLUDING CONTACT ITERATIONS IF PRESENT
                      36  PASSES THROUGH THE EQUATION SOLVER OF WHICH 
                      36  INVOLVE MATRIX DECOMPOSITION, INCLUDING
                       0  DECOMPOSITION(S) OF THE MASS MATRIX
                       1  REORDERING OF EQUATIONS TO MINIMIZE WAVEFRONT
                       0  ADDITIONAL RESIDUAL EVALUATIONS FOR LINE SEARCHES
                       0  ADDITIONAL OPERATOR EVALUATIONS FOR LINE SEARCHES
                       3  WARNING MESSAGES DURING USER INPUT PROCESSING
                       1  WARNING MESSAGES DURING ANALYSIS
                       0  ANALYSIS WARNINGS ARE NUMERICAL PROBLEM MESSAGES
                       0  ANALYSIS WARNINGS ARE NEGATIVE EIGENVALUE MESSAGES
                       0  ERROR MESSAGES



     JOB TIME SUMMARY
       USER TIME (SEC)      =      8.1    
       SYSTEM TIME (SEC)    =      1.0    
       TOTAL CPU TIME (SEC) =      9.1    
       WALLCLOCK TIME (SEC) =            7
       MEMORY PEAK (GB)     =            0
